"""Bulk history review uses the same permission, identity and publication boundaries."""
import pytest

def login_as(client, user):
    client.post('/logout')
    response = client.post('/login', data={'username': user.username, 'password': 'Tester-1234'})
    assert response.status_code == 302


def milestone():
    return {'title': 'Delivered to operator', 'event_type': 'delivered', 'event_year': 1954,
            'source_name': 'Museum archive, page 12'}


URL = '/api/v1/history/bulk'


def row(a, **changes):
    return {**milestone(), 'aircraft_id': a.id,
            'expected_identity': {'full_designation': a.full_designation,
                                  'tail_number': a.tail_number,
                                  'construction_number': a.construction_number},
            **changes}


def test_bulk_history_preview_apply_and_review(admin_client, client, make_aircraft, make_museum, make_link):
    a = make_aircraft(tail_number='001', construction_number='C-123')
    make_link(a, make_museum())
    payload = {'rows': [row(a), row(a)]}
    preview = admin_client.post(URL, json=payload)
    assert preview.status_code == 200
    assert [r['status'] for r in preview.json['rows']] == ['draft', 'duplicate']
    manage = f'/api/v1/aircraft/{a.id}/history/manage'
    public = f'/api/v1/aircraft/{a.id}/history'
    assert admin_client.get(manage).json == []
    applied = admin_client.post(URL, json={**payload, 'apply': True})
    assert applied.status_code == 200
    assert applied.json['created'] == 1
    event = admin_client.get(manage).json[0]
    assert not event['is_published']
    assert event['event_month'] is None and event['event_day'] is None
    assert client.get(public).json == []
    assert admin_client.post(URL, json={**payload, 'apply': True}).json['created'] == 0
    assert admin_client.patch(f"/api/v1/history/{event['id']}", json={'is_published': True}).status_code == 200
    assert client.get(public).json[0]['id'] == event['id']
    retry = admin_client.post(URL, json={**payload, 'apply': True})
    assert retry.status_code == 200 and retry.json['created'] == 0
    assert client.get(public).json[0]['is_published']
    assert a.tail_number == '001' and a.museum_links.count() == 1


@pytest.mark.parametrize('bad', [
    {'expected_identity': {'full_designation': 'Wrong', 'tail_number': '001'}},
    {'expected_identity': {'full_designation': 'B-17'}},
    {'source_name': '', 'source_url': None},
    {'event_year': 1900, 'event_month': 2, 'event_day': 29},
    {'is_published': True}, {'is_published': 'false'}, {'aircraft_id': True},
    {'unknown_field': 'ignore me'},
])
def test_invalid_row_blocks_entire_batch(admin_client, make_aircraft, bad):
    a = make_aircraft(tail_number='001')
    payload = {'rows': [row(a), row(a, **bad)], 'apply': True}
    response = admin_client.post(URL, json=payload)
    assert response.status_code == 400 and response.json['blocked']
    assert response.json['created'] == 0
    assert admin_client.get(f'/api/v1/aircraft/{a.id}/history/manage').json == []


def test_conflicts_and_stale_identity_fail_closed(admin_client, make_aircraft):
    a = make_aircraft(tail_number='001')
    original = row(a)
    assert admin_client.post(URL, json={'rows': [original], 'apply': True}).status_code == 200
    altered = {**original, 'source_name': 'Other source'}
    response = admin_client.post(URL, json={'rows': [altered], 'apply': True})
    assert response.status_code == 400 and response.json['rows'][0]['status'] == 'conflict'
    assert admin_client.patch(f'/api/v1/aircraft/{a.id}', json={'tail_number': '002'}).status_code == 200
    stale = admin_client.post(URL, json={'rows': [original], 'apply': True})
    assert stale.status_code == 400 and stale.json['rows'][0]['status'] == 'invalid'
    assert len(admin_client.get(f'/api/v1/aircraft/{a.id}/history/manage').json) == 1


def test_bulk_history_roles(client, viewer_user, manager_user, make_aircraft):
    a = make_aircraft(tail_number='001')
    payload = {'rows': [row(a)]}
    assert client.post(URL, json=payload).status_code == 401
    login_as(client, viewer_user)
    assert client.post(URL, json=payload).status_code == 403
    login_as(client, manager_user)
    assert client.post(URL, json=payload).status_code == 200

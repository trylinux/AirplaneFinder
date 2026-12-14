import gzip
import hashlib
import json
from datetime import datetime, timedelta, timezone

from models import AircraftFact, AircraftHistoryEvent, AircraftType
from offline_catalog import KINDS, database_snapshot, publish_snapshot


def test_snapshot_contains_public_relations_not_drafts_or_accounts(client, admin_user,
                                                                 make_aircraft, make_museum,
                                                                 make_link, db_session, tmp_path):
    aircraft = make_aircraft(model='OFFLINE', tail_number='SNAPSHOT')
    museum = make_museum(website='javascript:bad()')
    make_link(aircraft, museum, notes='Exhibit provenance')
    for published in (True, False):
        db_session.add(AircraftHistoryEvent(aircraft_id=aircraft.id, title=f'history-{published}',
                                            is_published=published, source_name='Archive'))
        db_session.add(AircraftFact(fact=f'fact-{published}', is_active=published,
                                    created_by=admin_user.id))
        item = AircraftType(model='OFFLINE' if published else 'PRIVATE',
                            display_name=f'type-{published}', description='Source text',
                            slug=f'offline-{published}', is_published=published)
        item.sync_key()
        db_session.add(item)
    db_session.commit()
    snapshot = database_snapshot()
    assert [h['title'] for h in snapshot['history']] == ['history-True']
    assert [f['fact'] for f in snapshot['facts']] == ['fact-True']
    assert [t['display_name'] for t in snapshot['types']] == ['type-True']
    assert snapshot['aircraft'][0]['type_id'] == snapshot['types'][0]['id']
    assert snapshot['exhibits'][0]['notes'] == 'Exhibit provenance'
    assert snapshot['museums'][0]['website'] is None
    raw = json.dumps(snapshot)
    assert admin_user.password_hash not in raw and 'created_by' not in raw
    manifest = publish_snapshot(snapshot, tmp_path)
    client.application.config['OFFLINE_CATALOG_DIR'] = str(tmp_path)
    response = client.get('/api/v1/offline/manifest')
    assert response.status_code == 200 and response.json == manifest
    packed = client.get(manifest['download_path'])
    assert packed.status_code == 200
    assert hashlib.sha256(packed.data).hexdigest() == manifest['sha256']
    document = json.loads(gzip.decompress(packed.data))
    assert document['aircraft'] == snapshot['aircraft']
    assert len(packed.data) == manifest['byte_size']
    assert len(gzip.decompress(packed.data)) == manifest['uncompressed_size']
    assert client.get(manifest['download_path'], headers={'If-None-Match': packed.headers['ETag']}).status_code == 304


def test_new_snapshot_handles_deletions_and_preserves_inflight_version(client, make_aircraft, db_session, tmp_path):
    aircraft = make_aircraft()
    first = publish_snapshot(database_snapshot(), tmp_path)
    db_session.delete(aircraft)
    db_session.commit()
    second = publish_snapshot(database_snapshot(), tmp_path)
    client.application.config['OFFLINE_CATALOG_DIR'] = str(tmp_path)
    assert client.get('/api/v1/offline/manifest').json['revision'] == second['revision']
    assert client.get(first['download_path']).status_code == 200
    assert json.loads(gzip.decompress(client.get(second['download_path']).data))['aircraft'] == []


def test_snapshot_exports_airframe_extent_and_per_museum_presence(
        client, make_aircraft, make_museum, make_link, db_session, tmp_path):
    aircraft = make_aircraft(completeness='cockpit', is_replica=True)
    recent = make_link(aircraft, make_museum(name='Recent Museum'))
    recent.presence_confidence = 'confirmed'
    recent.verified_at = datetime.now(timezone.utc).date()
    recent.verified_url = 'https://example.org/collection'
    stale = make_link(aircraft, make_museum(name='Stale Museum'))
    stale.presence_confidence = 'confirmed'
    stale.verified_at = recent.verified_at - timedelta(days=731)
    stale.verified_url = 'file:///old-source'
    db_session.commit()

    manifest = publish_snapshot(database_snapshot(), tmp_path)
    client.application.config['OFFLINE_CATALOG_DIR'] = str(tmp_path)
    document = json.loads(gzip.decompress(client.get(manifest['download_path']).data))

    record = document['aircraft'][0]
    assert record['completeness'] == 'cockpit'
    assert record['is_replica'] is True
    exhibits = {link['id']: link for link in document['exhibits']}
    assert exhibits[recent.id]['presence_effective'] == 'confirmed'
    assert exhibits[recent.id]['verified_at'] == recent.verified_at.isoformat()
    assert exhibits[recent.id]['verified_url'] == recent.verified_url
    assert exhibits[stale.id]['presence_confidence'] == 'confirmed'
    assert exhibits[stale.id]['presence_effective'] == 'listed'
    assert exhibits[stale.id]['verified_url'] is None


def test_unchanged_snapshot_keeps_revision_and_timestamp(tmp_path):
    payload = {kind: [] for kind in KINDS}

    first = publish_snapshot(payload, tmp_path)
    second = publish_snapshot(payload, tmp_path)

    assert second == first
    assert len(list(tmp_path.glob('*.json.gz'))) == 1


def test_unchanged_snapshot_is_republished_if_file_is_corrupt(tmp_path):
    payload = {kind: [] for kind in KINDS}
    first = publish_snapshot(payload, tmp_path)
    (tmp_path / f"{first['revision']}.json.gz").write_bytes(b'incomplete')

    second = publish_snapshot(payload, tmp_path)

    packed = (tmp_path / f"{second['revision']}.json.gz").read_bytes()
    assert hashlib.sha256(packed).hexdigest() == second['sha256']


def test_unpublished_and_invalid_snapshot_paths(client, tmp_path):
    client.application.config['OFFLINE_CATALOG_DIR'] = str(tmp_path)
    assert client.get('/api/v1/offline/manifest').status_code == 503
    for token in ('manifest', 'bad', 'a'*64):
        assert client.get(f'/api/v1/offline/snapshots/{token}.json.gz').status_code == 404


def test_offline_export_type_resolution_matches_server(client, make_aircraft, db_session):
    from models import AircraftTypeAlias
    aircraft = make_aircraft(manufacturer='Bell Helicopter', model='204')
    for scope in ('', 'Bell', 'Grumman'):
        item = AircraftType(model='UH-1'+scope, display_name='Iroquois', description='History',
                            slug='uh1'+scope.lower(), manufacturer_scope=scope, is_published=True)
        item.sync_key()
        alias = AircraftTypeAlias(designation='204', manufacturer_scope=scope)
        alias.sync_key()
        item.aliases.append(alias)
        db_session.add(item)
    db_session.commit()
    expected = AircraftType.resolve_for('204', manufacturer='Bell Helicopter')
    assert database_snapshot()['aircraft'][0]['type_id'] == expected.id

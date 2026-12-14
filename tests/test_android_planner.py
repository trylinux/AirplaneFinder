"""Parity checks for Android's offline catalog and trip planner."""
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import shutil
import subprocess

import pytest


def run_catalog(data, expression):
    node = os.environ.get('NODE_BINARY') or shutil.which('node')
    if not node:
        pytest.skip('Set NODE_BINARY to run the Android JavaScript parity tests.')
    module = Path(__file__).resolve().parents[1] / 'android/app/src/main/assets/catalog.js'
    program = (
        "const lib = require(process.argv[1]);"
        "const input = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));"
        "const model = lib.create(input.data);"
        f"process.stdout.write(JSON.stringify({expression}));"
    )
    result = subprocess.run([node, '-e', program, str(module)], input=json.dumps(data),
                            text=True, capture_output=True, check=True)
    return json.loads(result.stdout)


@pytest.mark.parametrize('round_trip,max_stops,radius', [(False, 5, 500), (True, 1, 500), (True, 8, 1)])
def test_offline_stop_selection_matches_server(client, make_aircraft, make_museum, make_link,
                                             round_trip, max_stops, radius):
    from offline_catalog import database_snapshot
    a, b = make_aircraft(model='X', tail_number='ONE'), make_aircraft(model='Y', tail_number='TWO')
    for index, access in enumerate(('restricted', 'public', 'appointment')):
        museum = make_museum(name=f'Site {index}', latitude=index * .1, longitude=0, access_type=access)
        make_link(a, museum)
        if index == 2:
            make_link(b, museum)
    payload = {'origin': {'latitude': 0, 'longitude': 0}, 'round_trip': round_trip,
               'max_stops': max_stops, 'radius_miles': radius,
               'targets': [{'kind': 'airframe', 'aircraft_id': a.id}, {'kind': 'airframe', 'aircraft_id': b.id}]}
    expected = client.post('/api/v1/trips/plan', json=payload).json
    data = {**database_snapshot(), 'meta': {'catalog_id': 'test', 'revision': '1'}}
    actual = run_catalog({'data': data, 'request': payload}, 'model.plan(input.request)')
    assert [s['museum']['id'] for s in actual['stops']] == [s['museum']['id'] for s in expected['stops']]
    assert actual['total_straight_line_miles'] == pytest.approx(expected['total_straight_line_miles'], abs=.1)
    assert len(actual['unmatched']) == len(expected['unmatched'])


def test_offline_aircraft_filters_match_website(client, make_aircraft, make_museum, make_link, db_session):
    from offline_catalog import database_snapshot

    today = datetime.now(timezone.utc).date()
    for serial, completeness, replica, age, status in (
        ('FRESH', 'complete', False, 730, 'on_display'),
        ('OLD', 'cockpit', True, 731, 'on_display'),
        ('STORAGE', 'complete', True, 0, 'in_storage'),
    ):
        aircraft = make_aircraft(model='X', tail_number=serial, completeness=completeness,
                                 is_replica=replica)
        link = make_link(aircraft, make_museum(name=serial), display_status=status)
        link.presence_confidence = 'confirmed'
        link.verified_at = today - timedelta(days=age)
    db_session.commit()
    filters = [
        {'replica': 'true'}, {'replica': 'false'}, {'completeness': 'partial'},
        {'completeness': 'complete'}, {'completeness': 'cockpit'},
        {'presence': 'confirmed'}, {'presence': 'listed'},
        {'presence': 'reported', 'replica': 'true', 'completeness': 'partial'},
    ]
    expected = [
        sorted(row['id'] for row in client.get('/api/v1/aircraft/search',
                                               query_string=query).json['results'])
        for query in filters
    ]

    assert run_catalog({'data': database_snapshot(), 'filters': filters},
                       'input.filters.map(filters => model.searchAircraft("", filters)'
                       '.map(a => a.id).sort((a, b) => a - b))') == expected


def test_old_snapshot_remains_browsable_without_fabricating_classifications():
    data = {'aircraft': [{'id': 1, 'model': 'X'}], 'museums': [], 'types': [],
            'exhibits': [{'aircraft_id': 1, 'display_status': 'on_display'}]}

    assert run_catalog({'data': data}, '''({
        all: model.searchAircraft("X").length,
        knownComplete: model.searchAircraft("X", {completeness: "complete"}).length,
        knownOriginal: model.searchAircraft("X", {replica: "false"}).length,
        evidence: lib.presenceLevel(input.data.exhibits[0])
    })''') == {'all': 1, 'knownComplete': 0, 'knownOriginal': 0, 'evidence': 'unverified'}


def test_cached_confirmation_expires_without_a_new_snapshot():
    exhibit = {'presence_confidence': 'confirmed', 'presence_effective': 'confirmed',
               'verified_at': '2024-01-01'}
    two_years = datetime(2024, 1, 1, tzinfo=timezone.utc) + timedelta(days=730)
    times = [two_years, two_years + timedelta(days=1)]

    assert run_catalog({
        'data': {'aircraft': [], 'museums': [], 'exhibits': [], 'types': []},
        'exhibit': exhibit,
        'times': [instant.timestamp() * 1000 for instant in times],
    }, 'input.times.map(now => lib.presenceLevel(input.exhibit, now))') == ['confirmed', 'listed']

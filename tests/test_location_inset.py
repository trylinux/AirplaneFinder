"""The location inset on museum and aircraft pages.

It is a real map of one museum's recorded coordinates, so it must carry that
museum's own position, and a museum with no coordinates must get no map at
all (not a placeholder, and not the map assets).
"""


def test_museum_with_coordinates_gets_a_map_of_its_own_position(client, make_museum):
    a = make_museum(name="North Field Museum", latitude=39.7811, longitude=-84.1107)
    b = make_museum(name="South Field Museum", latitude=-33.9000, longitude=151.2000)
    body_a = client.get(f"/museums/{a.id}").get_data(as_text=True)
    body_b = client.get(f"/museums/{b.id}").get_data(as_text=True)
    assert 'class="d-locmap"' in body_a and 'data-lat="39.7811' in body_a and 'data-lng="-84.1107' in body_a
    assert 'data-lat="-33.9' in body_b and 'data-lng="151.2' in body_b
    assert "js/location-inset.js" in body_a and "vendor/leaflet/leaflet.js" in body_a
    assert "vendor/leaflet/leaflet.css" in body_a


def test_museum_without_coordinates_gets_no_map(client, make_museum):
    m = make_museum(name="Unlocated Museum", latitude=None, longitude=None)
    body = client.get(f"/museums/{m.id}").get_data(as_text=True)
    assert "d-locmap" not in body
    assert "location-inset.js" not in body and "leaflet" not in body


def test_aircraft_page_maps_the_museum_that_holds_it(client, make_aircraft, make_museum, make_link):
    m = make_museum(name="Pinned Museum", latitude=51.5000, longitude=-0.1200)
    a = make_aircraft(manufacturer="Avro", model="Lancaster", tail_number="R5868")
    make_link(a, m)
    body = client.get(f"/aircraft/{a.id}").get_data(as_text=True)
    assert 'data-lat="51.5' in body and 'data-lng="-0.12' in body
    assert "js/location-inset.js" in body


def test_aircraft_page_has_no_map_without_a_located_museum(client, make_aircraft, make_museum, make_link):
    unplaced = make_aircraft(manufacturer="Avro", model="Vulcan", tail_number="XH558")
    assert "d-locmap" not in client.get(f"/aircraft/{unplaced.id}").get_data(as_text=True)
    m = make_museum(name="No Fix Museum", latitude=None, longitude=None)
    held = make_aircraft(manufacturer="Avro", model="Shackleton", tail_number="WR963")
    make_link(held, m)
    body = client.get(f"/aircraft/{held.id}").get_data(as_text=True)
    assert "d-locmap" not in body and "location-inset.js" not in body


def test_the_shared_decorative_chart_is_gone(client, make_museum):
    m = make_museum(name="Any Museum", latitude=10.0, longitude=10.0)
    assert "d-chart" not in client.get(f"/museums/{m.id}").get_data(as_text=True)

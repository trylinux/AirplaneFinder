/* Location inset on object pages: one pin on a small map, at the museum's
 * recorded coordinates. It cannot be dragged or wheel-zoomed, so it never
 * traps a scrolling page; the +/- buttons answer "where in the world is
 * that?". If Leaflet or the tiles fail, the inset removes itself rather
 * than leaving an empty box.
 */
(function () {
    'use strict';
    document.querySelectorAll('.d-locmap').forEach(function (el) {
        var lat = parseFloat(el.dataset.lat), lng = parseFloat(el.dataset.lng);
        if (!window.L || !isFinite(lat) || !isFinite(lng)) { el.remove(); return; }
        var map = L.map(el, {
            center: [lat, lng], zoom: 9, minZoom: 2, maxZoom: 16,
            dragging: false, scrollWheelZoom: false, doubleClickZoom: false,
            touchZoom: false, boxZoom: false, keyboard: false, tap: false
        });
        var loaded = false;
        L.tileLayer(el.dataset.tileUrl, {maxZoom: 19, attribution: el.dataset.attribution})
            .on('tileload', function () { loaded = true; })
            .on('tileerror', function () { if (!loaded) { map.remove(); el.remove(); } })
            .addTo(map);
        L.marker([lat, lng], {
            interactive: false, keyboard: false,
            icon: L.divIcon({className: 'd-locpin', iconSize: [18, 18], iconAnchor: [9, 9]})
        }).addTo(map);
        /* Zooming keeps the pin centred, since the map cannot be panned. */
        map.on('zoomend', function () { map.panTo([lat, lng], {animate: false}); });
    });
})();

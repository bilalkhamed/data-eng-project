// Zoom buttons, reset, and flying to a country.
(function () {
    const WORLD = { center: [0, 25], zoom: 0 }; // the map's bounds raise the zoom until it fits
    const FLY_DELAY_MS = 350; // wait for a pause in typing, and for the recoloring to finish
    let flyTimer = null;

    // Moves the map. Plotly undoes moves that were not made by the user on its next
    // update, so this one is marked as the user's (originalEvent) and as a scroll in
    // progress (wheeling), which Plotly does not interrupt and clears at the end.
    function move(method, target) {
        const subplot = window.worldMap.subplot();
        if (!subplot) return;
        subplot.map[method](...target, { originalEvent: {} });
        subplot.wheeling = subplot.map.isMoving();
    }

    // Bounds of the biggest part, so that France means Europe and not its islands.
    function mainBounds(shape) {
        const { type, coordinates } = shape.geometry;
        const parts = type === 'Polygon' ? [coordinates] : coordinates;
        const boxes = parts.map(([ring]) => {
            const lons = ring.map((point) => point[0]);
            const lats = ring.map((point) => point[1]);
            return [Math.min(...lons), Math.min(...lats), Math.max(...lons), Math.max(...lats)];
        });
        const size = ([west, south, east, north]) => (east - west) * (north - south);
        return boxes.reduce((biggest, box) => (size(box) > size(biggest) ? box : biggest));
    }

    async function flyTo({ name, lat, lon }) {
        const shape = (await window.worldMap.shapes).get(name);
        if (shape) {
            move('fitBounds', [mainBounds(shape), { padding: 110, maxZoom: 6, duration: 1400 }]);
        } else {
            move('flyTo', [{ center: [lon, lat], zoom: 6, duration: 1400 }]);
        }
    }

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.mapView = {
        buttons() {
            clearTimeout(flyTimer);
            const button = window.dash_clientside.callback_context.triggered_id;
            if (button === 'zoom-in') move('zoomIn', [{}]);
            if (button === 'zoom-out') move('zoomOut', [{}]);
            if (button === 'zoom-reset') move('flyTo', [{ ...WORLD, duration: 1000 }]);
        },
        flyToMatch(country) {
            clearTimeout(flyTimer);
            if (country) flyTimer = setTimeout(() => flyTo(country), FLY_DELAY_MS);
        },
    };
})();

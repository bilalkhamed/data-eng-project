// Zoom buttons, reset, and flying to a country.
(function () {
    const WORLD = { center: [0, 25], zoom: 0 }; // the map's lowest zoom raises this until the world fits
    const FLY_DELAY_MS = 350; // wait for a pause in typing, and for the recoloring to finish
    const FLY_MS = 1400;
    // On phones, long countries such as Chile would need a zoom so low that the map
    // cannot move up far enough to show them above the panel.
    const MIN_SHEET_ZOOM = 1.8;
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

    // Bounds of the biggest part and any other big part close to it. So New Zealand
    // means both main islands, but France does not include its overseas regions.
    function mainBounds(shape) {
        const { type, coordinates } = shape.geometry;
        const parts = type === 'Polygon' ? [coordinates] : coordinates;
        const boxes = parts.map(([ring]) => {
            const lons = ring.map((point) => point[0]);
            const lats = ring.map((point) => point[1]);
            return [Math.min(...lons), Math.min(...lats), Math.max(...lons), Math.max(...lats)];
        });
        const size = ([west, south, east, north]) => (east - west) * (north - south);
        const main = boxes.reduce((biggest, box) => (size(box) > size(biggest) ? box : biggest));
        const gap = (box) => Math.max(box[0] - main[2], main[0] - box[2], box[1] - main[3], main[1] - box[3]);
        const shown = boxes.filter((box) => size(box) >= size(main) / 4 && gap(box) < 10); // degrees
        return [0, 1, 2, 3].map((side) => (side < 2 ? Math.min : Math.max)(...shown.map((box) => box[side])));
    }

    // Space the panel covers: on the right, or at the bottom on small screens.
    function panelSpace() {
        const panel = document.getElementById('country-panel');
        const isSheet = matchMedia('(max-width: 1000px)').matches;
        return { right: isSheet ? 0 : panel.offsetWidth + 16, bottom: isSheet ? panel.offsetHeight : 0 };
    }

    async function flyTo({ name, lat, lon }) {
        await window.worldMap.ready;
        const shape = (await window.worldMap.shapes).get(name);
        const { right, bottom } = panelSpace();
        if (shape) {
            const margin = Math.min(90, window.innerWidth * 0.08);
            const header = document.querySelector('.header').getBoundingClientRect().bottom;
            const padding = { top: header + 16, left: margin, right: margin + right, bottom: margin + bottom };
            const bounds = mainBounds(shape);
            const { zoom } = window.worldMap.get().cameraForBounds(bounds, { padding });
            if (bottom && zoom < MIN_SHEET_ZOOM) {
                const [west, south, east, north] = bounds;
                const offset = [0, (padding.top - padding.bottom) / 2];
                move('flyTo', [{ center: [(west + east) / 2, (south + north) / 2], offset, zoom: MIN_SHEET_ZOOM, duration: FLY_MS }]);
            } else {
                move('fitBounds', [bounds, { padding, maxZoom: 6, duration: FLY_MS }]);
            }
        } else {
            move('flyTo', [{ center: [lon, lat], offset: [-right / 2, -bottom / 2], zoom: 6, duration: FLY_MS }]);
        }
    }

    function isBehindPanel({ lat, lon }) {
        const map = window.worldMap.get();
        const { right, bottom } = panelSpace();
        const { x, y } = map.project([lon, lat]);
        return x > map.getContainer().clientWidth - right || y > map.getContainer().clientHeight - bottom;
    }

    window.mapView = {
        // Fly to a country, unless the user clicked it on the map and can still see it.
        goTo(country) {
            clearTimeout(flyTimer);
            if (country.from_map && !isBehindPanel(country)) return;
            flyTimer = setTimeout(() => flyTo(country), country.from_map ? 0 : FLY_DELAY_MS);
        },
    };

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.mapView = {
        buttons() {
            clearTimeout(flyTimer);
            const button = window.dash_clientside.callback_context.triggered_id;
            if (button === 'zoom-in') move('zoomIn', [{}]);
            if (button === 'zoom-out') move('zoomOut', [{}]);
            if (button === 'zoom-reset') move('flyTo', [{ ...WORLD, duration: 1000 }]);
        },
    };
})();

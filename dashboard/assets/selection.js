// Reacts to the selected country, and lets go of it on Esc or a click on the sea.
(function () {
    const CLICK_TOLERANCE_PX = 5; // more movement than this is a drag
    const HIT_PX = 8; // same as hoverdistance in world_map.py
    let pressedAt = null;

    async function markOnMap(country) {
        const hasShape = country && (await window.worldMap.shapes).has(country.name);
        // Countries without a shape are dots, so mark the dot instead.
        window.mapMarks.set('selected', hasShape ? { name: country.name } : country);
    }

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.selection = {
        show(country) {
            markOnMap(country);
            // A link to this country, without adding a step to the Back button.
            history.replaceState(null, '', country ? `?country=${country.slug}` : window.location.pathname);
            if (country) window.mapView.goTo(country);
        },
    };

    function close() {
        window.dash_clientside.set_props('selected-country', { data: null });
    }

    // Asks the map itself, because the hover card can lag behind a quick click.
    function isOverCountry({ clientX, clientY }) {
        const map = window.worldMap.get();
        const box = map.getContainer().getBoundingClientRect();
        const [x, y] = [clientX - box.x, clientY - box.y];
        const around = [[x - HIT_PX, y - HIT_PX], [x + HIT_PX, y + HIT_PX]];
        return map.queryRenderedFeatures(around).some(({ layer }) => layer.type === 'fill' || layer.type === 'circle');
    }

    const isOpen = () => document.getElementById('country-panel')?.classList.contains('open');

    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && isOpen()) close();
    });

    document.addEventListener('mousedown', (event) => {
        pressedAt = event.target.closest?.('#world-map') ? { x: event.clientX, y: event.clientY } : null;
    }, true);

    document.addEventListener('click', (event) => {
        if (!pressedAt || !isOpen() || !event.target.closest?.('#world-map')) return;
        const moved = Math.hypot(event.clientX - pressedAt.x, event.clientY - pressedAt.y);
        if (moved <= CLICK_TOLERANCE_PX && !isOverCountry(event)) close();
    });
})();

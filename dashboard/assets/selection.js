// Reacts to the selected country and the one it is compared with, and lets go of it on Esc or a click on the sea.
(function () {
    const CLICK_TOLERANCE_PX = 5; // more movement than this is a drag
    const HIT_PX = 8; // same as hoverdistance in world_map.py
    let pressedAt = null;

    let shown = null; // names of the countries the map last moved for

    async function markOnMap(id, country) {
        const hasShape = country && (await window.worldMap.shapes).has(country.name);
        // Countries without a shape are dots, so mark the dot instead.
        window.mapMarks.set(id, hasShape ? { name: country.name } : country);
    }

    function link(country, other) {
        return `?country=${country.slug}${other ? `&compare=${other.slug}` : ''}`;
    }

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.selection = {
        // first is the country that the selected one is compared with, if any.
        show(country, first) {
            const other = country && first && first.name !== country.name ? first : null;
            markOnMap('selected', country);
            markOnMap('first', other);
            // A link to this country, without adding a step to the Back button.
            history.replaceState(null, '', country ? link(country, other) : window.location.pathname);
            // Starting or ending a comparison leaves the map where it is.
            const names = country && [country.name, other?.name];
            const isNew = country && (names[0] !== shown?.[0] || (other && names[1] !== shown[1]));
            shown = names;
            if (isNew) window.mapView.goTo(country, other);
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

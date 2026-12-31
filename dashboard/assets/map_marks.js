// Tints and outlines countries: the one under the mouse, the selected one and the
// one it is compared with.
// It draws on Plotly's underlying MapLibre map directly, because asking Plotly
// to redraw every country on each mouse move would be slow.
(function () {
    const marks = {
        first: { tint: 0.45, line: 2.5, features: [], color: '--first' },
        selected: { tint: 0.45, line: 2.5, features: [], color: '--mark' },
        hover: { tint: 0.3, line: 2, features: [], color: '--mark' },
    };

    function addLayers(map, id, { tint, line }) {
        const area = ['==', ['geometry-type'], 'Polygon'];
        const dot = ['==', ['geometry-type'], 'Point'];
        map.addSource(id, { type: 'geojson', data: { type: 'FeatureCollection', features: [] } });
        map.addLayer({ id: `${id}-fill`, type: 'fill', source: id, filter: area, paint: { 'fill-opacity': tint } });
        map.addLayer({ id: `${id}-line`, type: 'line', source: id, filter: area, paint: { 'line-width': line }, layout: { 'line-join': 'round' } });
        map.addLayer({ id: `${id}-dot`, type: 'circle', source: id, filter: dot, paint: { 'circle-radius': 7, 'circle-opacity': tint, 'circle-stroke-width': line } });
    }

    // Plotly puts its layers back on top whenever it recolors the map. Areas go
    // under the dots, so small countries stay visible.
    function raiseLayers(map, id) {
        const own = Object.keys(marks).map((name) => `${name}-dot`);
        const firstDots = map.getStyle().layers.find((layer) => layer.type === 'circle' && !own.includes(layer.id));
        map.moveLayer(`${id}-fill`, firstDots?.id);
        map.moveLayer(`${id}-line`, firstDots?.id);
        map.moveLayer(`${id}-dot`);
    }

    function applyThemeColors(map, id) {
        const css = getComputedStyle(document.documentElement);
        const fill = css.getPropertyValue(`${marks[id].color}-fill`).trim();
        const outline = css.getPropertyValue(`${marks[id].color}-outline`).trim();
        map.setPaintProperty(`${id}-fill`, 'fill-color', fill);
        map.setPaintProperty(`${id}-line`, 'line-color', outline);
        map.setPaintProperty(`${id}-dot`, 'circle-color', fill);
        map.setPaintProperty(`${id}-dot`, 'circle-stroke-color', outline);
    }

    function draw(id) {
        const map = window.worldMap.get();
        if (!map) return;
        if (!map.getSource(id)) addLayers(map, id, marks[id]);
        raiseLayers(map, id);
        applyThemeColors(map, id);
        map.getSource(id).setData({ type: 'FeatureCollection', features: marks[id].features });
    }

    window.mapMarks = {
        // country is { name, lat, lon }, or null to remove the mark. lat and lon
        // are only needed when the country has a dot.
        async set(id, country) {
            marks[id].wanted = country?.name;
            await window.worldMap.ready;
            const shape = (await window.worldMap.shapes).get(country?.name);
            if (marks[id].wanted !== country?.name) return; // changed again meanwhile
            marks[id].features = shape ? [shape] : [];
            if (country && country.lon !== undefined) {
                marks[id].features.push({ type: 'Feature', properties: {}, geometry: { type: 'Point', coordinates: [country.lon, country.lat] } });
            }
            draw(id);
        },
        redraw() {
            Object.keys(marks).filter((id) => marks[id].features.length).forEach(draw);
        },
    };

    window.worldMap.ready.then(() => window.worldMap.plot().on('plotly_afterplot', window.mapMarks.redraw));
})();

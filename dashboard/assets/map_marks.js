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

    // A tint would change the colors of a heatmap.
    let outlineOnly = false;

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
        // The brighter color stands out more from the greens of a heatmap.
        map.setPaintProperty(`${id}-line`, 'line-color', outlineOnly ? fill : outline);
        map.setPaintProperty(`${id}-line`, 'line-width', marks[id].line + (outlineOnly ? 1.5 : 0));
        map.setPaintProperty(`${id}-dot`, 'circle-color', fill);
        map.setPaintProperty(`${id}-dot`, 'circle-stroke-color', outlineOnly ? fill : outline);
    }

    function applyTint(map, id) {
        const tint = outlineOnly ? 0 : marks[id].tint;
        map.setPaintProperty(`${id}-fill`, 'fill-opacity', tint);
        map.setPaintProperty(`${id}-dot`, 'circle-opacity', tint);
    }

    function draw(id) {
        const map = window.worldMap.get();
        if (!map) return;
        if (!map.getSource(id)) addLayers(map, id, marks[id]);
        raiseLayers(map, id);
        applyThemeColors(map, id);
        applyTint(map, id);
        map.getSource(id).setData({ type: 'FeatureCollection', features: marks[id].features });
    }

    window.mapMarks = {
        // country is { name, lat, lon }, or null to remove the mark. lat and lon
        // are only needed when the country has a dot, and center is for its name in shown().
        async set(id, country) {
            marks[id].wanted = country?.name;
            await window.worldMap.ready;
            const shape = (await window.worldMap.shapes).get(country?.name);
            if (marks[id].wanted !== country?.name) return; // changed again meanwhile
            marks[id].center = country?.center ?? [country?.lon, country?.lat];
            marks[id].features = shape ? [shape] : [];
            if (country && country.lon !== undefined) {
                marks[id].features.push({ type: 'Feature', properties: {}, geometry: { type: 'Point', coordinates: [country.lon, country.lat] } });
            }
            draw(id);
        },
        setOutlineOnly(value) {
            outlineOnly = value;
            this.redraw();
        },
        // For a downloaded image: the selected country and the one it is compared with.
        shown() {
            const css = getComputedStyle(document.documentElement);
            return ['first', 'selected'].filter((id) => marks[id].features.length).map((id) => ({
                name: marks[id].wanted,
                features: marks[id].features,
                center: marks[id].center,
                color: css.getPropertyValue(`${marks[id].color}-${outlineOnly ? 'fill' : 'outline'}`).trim(),
            }));
        },
        redraw() {
            Object.keys(marks).filter((id) => marks[id].features.length).forEach(draw);
        },
    };

    window.worldMap.ready.then(() => window.worldMap.plot().on('plotly_afterplot', window.mapMarks.redraw));
})();

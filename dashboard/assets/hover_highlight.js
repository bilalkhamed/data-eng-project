// Fills and outlines the country under the mouse.
// It draws on Plotly's underlying MapLibre map directly, because asking Plotly
// to redraw every country on each mouse move would be slow.
(function () {
    const SOURCE = 'hovered-country';
    const EMPTY = { type: 'FeatureCollection', features: [] };
    let hoveredName = null;

    const shapes = fetch('/assets/countries.geojson')
        .then((response) => response.json())
        .then((geojson) => new Map(geojson.features.map((shape) => [shape.id, shape])));

    function getMap() {
        const plot = document.querySelector('#world-map .js-plotly-plot');
        return plot?._fullLayout?.map?._subplot?.map;
    }

    function addLayers(map) {
        map.addSource(SOURCE, { type: 'geojson', data: EMPTY });
        const area = ['==', ['geometry-type'], 'Polygon'];
        const dot = ['==', ['geometry-type'], 'Point'];
        map.addLayer({ id: 'hover-fill', type: 'fill', source: SOURCE, filter: area, paint: { 'fill-opacity': 0.35 } });
        map.addLayer({ id: 'hover-line', type: 'line', source: SOURCE, filter: area, paint: { 'line-width': 2 }, layout: { 'line-join': 'round' } });
        map.addLayer({ id: 'hover-dot', type: 'circle', source: SOURCE, filter: dot, paint: { 'circle-radius': 7, 'circle-opacity': 0.35, 'circle-stroke-width': 2 } });
    }

    // Plotly puts its layers back on top whenever it recolors the map. Areas go
    // under the dots, so small countries stay visible.
    function raiseLayers(map) {
        const firstDots = map.getStyle().layers.find((layer) => layer.type === 'circle' && layer.id !== 'hover-dot');
        map.moveLayer('hover-fill', firstDots?.id);
        map.moveLayer('hover-line', firstDots?.id);
        map.moveLayer('hover-dot');
    }

    function applyThemeColors(map) {
        const css = getComputedStyle(document.documentElement);
        const fill = css.getPropertyValue('--hover-fill').trim();
        const outline = css.getPropertyValue('--hover-outline').trim();
        map.setPaintProperty('hover-fill', 'fill-color', fill);
        map.setPaintProperty('hover-line', 'line-color', outline);
        map.setPaintProperty('hover-dot', 'circle-color', fill);
        map.setPaintProperty('hover-dot', 'circle-stroke-color', outline);
    }

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.hoverHighlight = {
        async show(hoverData) {
            const point = hoverData?.points[0];
            const name = point?.customdata?.[0] ?? null;
            hoveredName = name;
            const shape = (await shapes).get(name);
            const map = getMap();
            if (!map || hoveredName !== name) return; // the mouse has already moved on
            if (!map.getSource(SOURCE)) addLayers(map);
            raiseLayers(map);
            applyThemeColors(map);
            const dot = { type: 'Feature', properties: {}, geometry: { type: 'Point', coordinates: [point?.lon, point?.lat] } };
            map.getSource(SOURCE).setData(name === null ? EMPTY : shape ?? dot);
        },
    };
})();

// Shared by the scripts that work on the map directly.
window.worldMap = {
    // Plotly's wrapper around the MapLibre map.
    subplot() {
        const plot = document.querySelector('#world-map .js-plotly-plot');
        return plot?._fullLayout?.map?._subplot;
    },
    // The MapLibre map itself.
    get() {
        return this.subplot()?.map;
    },
    // Country shapes by name.
    shapes: fetch('/assets/countries.geojson')
        .then((response) => response.json())
        .then((geojson) => new Map(geojson.features.map((shape) => [shape.id, shape]))),
};

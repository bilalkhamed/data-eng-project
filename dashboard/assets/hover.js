// Runs everything that reacts to the mouse moving over a country. It is one
// callback because Dash keeps only one callback without outputs per input.
window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.hover = {
    show(hoverData) {
        window.dash_clientside.tooltip.show(hoverData);
        const point = hoverData?.points[0];
        const name = point?.customdata?.[0];
        window.mapMarks.set('hover', name ? { name, lat: point.lat, lon: point.lon } : null);
    },
};

// Plotly does not notice the mouse leaving a map, so tell it to end the hover.
document.addEventListener('mouseout', (event) => {
    const graph = event.target.closest?.('#world-map');
    if (!graph || graph.contains(event.relatedTarget)) return;
    window.Plotly?.Fx.unhover(graph.querySelector('.js-plotly-plot'), event);
});

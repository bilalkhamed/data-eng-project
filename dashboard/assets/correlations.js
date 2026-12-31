// Hovering and clicking the squares of the correlation heatmap.
(function () {
    // Dash leaves out the extra data of heatmaps, so read it from the chart.
    function squareOf(event) {
        const point = event?.points[0];
        return point && document.querySelector('#chart-correlations .js-plotly-plot').data[0].customdata[point.y][point.x];
    }

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.correlations = {
        hover(hoverData) {
            const square = squareOf(hoverData);
            window.dash_clientside.tooltip.show(square ? { points: [{ customdata: square }] } : null);
        },

        // Opens the clicked pair in the scatter plot.
        openPair(clickData) {
            const square = squareOf(clickData);
            if (!square) throw window.dash_clientside.PreventUpdate;
            const [x, y] = square.slice(-2);
            const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
            document.getElementById('charts-page').scrollTo({ top: 0, behavior: calm ? 'auto' : 'smooth' });
            return [x, y, null]; // forget the click, so the same square can be clicked again
        },
    };
})();

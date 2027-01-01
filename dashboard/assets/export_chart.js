// The image of a chart: the region colors, the chart and its note. See export.js.
(function () {
    const { PADDING, SANS, measure, color, text } = window.exportImage;
    const WIDTH = 820;
    const INNER = WIDTH - 2 * PADDING;

    async function plotSvg(plot, height) {
        const layout = structuredClone(plot.layout);
        // On the page these colors come from charts.css.
        Object.assign(layout, { width: INNER, height, autosize: false });
        layout.font = { ...layout.font, color: color('text'), size: 13 };
        ['xaxis', 'yaxis'].forEach((axis) => { layout[axis] = { ...layout[axis], gridcolor: color('line') }; });
        const url = await window.Plotly.toImage({ data: plot.data, layout }, { format: 'svg', width: INNER, height });
        return decodeURIComponent(url.slice(url.indexOf(',') + 1));
    }

    function regionLegend(plot, y) {
        const shown = new Set(plot.data.flatMap((trace) => (trace.customdata ?? []).map((mark) => (typeof mark?.[2] === 'string' ? mark[2].split('\n')[0] : null))));
        const theme = document.documentElement.getAttribute('data-bs-theme') === 'dark' ? 'dark' : 'light';
        let x = PADDING;
        measure.font = `500 12px ${SANS}`;
        return [...document.querySelector('.region-legend').querySelectorAll('.region-name')].filter((item) => shown.has(item.textContent)).map((item) => {
            const dot = getComputedStyle(item.querySelector(`.only-${theme}`)).backgroundColor;
            const entry = `<circle cx="${x + 5}" cy="${y - 4}" r="5" fill="${dot}"/>${text(item.textContent, x + 16, y, { weight: 500 })}`;
            x += 16 + measure.measureText(item.textContent).width + 20;
            return entry;
        }).join('');
    }

    window.exportImage.sources.chart = async (id) => {
        const plot = document.querySelector(`#${id} .js-plotly-plot`);
        const { title, height } = plot.layout.meta;
        // The filters do not change the model page.
        const filters = document.documentElement.dataset.view === 'charts' ? window.exportImage.filters() : '';
        const svg = await plotSvg(plot, height);
        return {
            title: title ?? document.getElementById(`${id}-title`).textContent,
            subtitle: filters && `Only ${filters}`,
            note: document.getElementById(`${id}-note`).textContent,
            width: WIDTH,
            parts: [
                { height: 20, draw: (y) => regionLegend(plot, y + 4) },
                { height, draw: (y) => svg.replace('<svg ', `<svg x="${PADDING}" y="${y}" `) },
            ],
        };
    };
})();

// The image of the map: the countries in their current colors, with the legend below.
// It is drawn from the shapes and not copied from the screen, so it is sharp at any
// size. It shows the whole world, or the area the user zoomed in to. See export.js.
(function () {
    const { PADDING, SANS, measure, color, text } = window.exportImage;
    const WIDTH = 1100;
    const INNER = WIDTH - 2 * PADDING;
    const TILE_SIZE = 512; // width of the whole world at zoom 0
    const WORLD_LATITUDES = [84, -58]; // without the empty south
    const MAX_RATIO = 0.9; // height to width, for tall windows such as phones
    const DETAIL = 0.3; // points of a shape closer together than this many pixels are skipped

    // Web Mercator, like the map: the world goes from 0 to 1 in both directions.
    const mercatorX = (lon) => (lon + 180) / 360;
    const mercatorY = (lat) => (1 - Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI) / 360)) / Math.PI) / 2;

    // The part of the world to draw, as { left, top, width, height } in Mercator units.
    function visibleArea(map) {
        if (map.getZoom() <= window.worldMap.startZoom + 0.1) {
            const [top, bottom] = WORLD_LATITUDES.map(mercatorY);
            return { left: 0, top, width: 1, height: bottom - top };
        }
        const { right, bottom } = window.mapView.panelSpace();
        const isOpen = document.getElementById('country-panel').classList.contains('open');
        const pixels = TILE_SIZE * 2 ** map.getZoom();
        const { clientWidth, clientHeight } = map.getContainer();
        const width = (clientWidth - (isOpen ? right : 0)) / pixels;
        const full = (clientHeight - (isOpen ? bottom : 0)) / pixels;
        const height = Math.min(full, width * MAX_RATIO);
        const center = map.getCenter();
        return {
            left: mercatorX(center.lng) - clientWidth / 2 / pixels,
            top: mercatorY(center.lat) - clientHeight / 2 / pixels + (full - height) / 2,
            width, height,
        };
    }

    // The color of a value from 0 to 1. Two steps at one place are a sharp change.
    function colorAt(scale, value) {
        const next = scale.findIndex(([place]) => place > value);
        if (next === -1) return scale.at(-1)[1];
        const [[start, from], [end, to]] = [scale[next - 1], scale[next]];
        const share = (value - start) / (end - start);
        const channel = (hex, i) => parseInt(hex.slice(1 + 2 * i, 3 + 2 * i), 16);
        return `rgb(${[0, 1, 2].map((i) => Math.round(channel(from, i) + (channel(to, i) - channel(from, i)) * share))})`;
    }

    // Draws on the visible area. The world repeats, so an area across the Pacific needs more than one copy.
    function painter({ left, top, width, height }) {
        const scale = INNER / width;
        const turns = [];
        for (let turn = Math.floor(left); turn < left + width; turn += 1) turns.push(turn);
        const toX = (lon, turn) => (mercatorX(lon) + turn - left) * scale;
        const toY = (lat) => (mercatorY(lat) - top) * scale;

        function ringPath(ring, turn) {
            const points = [];
            let last = null;
            let [west, east, north, south] = [Infinity, -Infinity, Infinity, -Infinity];
            ring.forEach(([lon, lat], i) => {
                const [x, y] = [toX(lon, turn), toY(Math.max(-85, lat))];
                [west, east, north, south] = [Math.min(west, x), Math.max(east, x), Math.min(north, y), Math.max(south, y)];
                if (last && i < ring.length - 1 && Math.hypot(x - last[0], y - last[1]) < DETAIL) return;
                last = [x, y];
                points.push(`${x.toFixed(1)} ${y.toFixed(1)}`);
            });
            const isVisible = east > 0 && west < INNER && south > 0 && north < height * scale;
            return isVisible ? `M${points.join('L')}Z` : '';
        }

        return {
            height: height * scale,
            shape({ geometry: { type, coordinates } }, style) {
                const parts = type === 'Polygon' ? [coordinates] : coordinates;
                const path = turns.flatMap((turn) => parts.flat().map((ring) => ringPath(ring, turn))).join('');
                return path && `<path d="${path}" fill-rule="evenodd" stroke-linejoin="round" ${style}/>`;
            },
            at: (lon, lat, draw) => turns.map((turn) => draw(toX(lon, turn), toY(lat))).join(''),
        };
    }

    function gridLines(paint) {
        const style = 'stroke="#b8892b" stroke-opacity="0.3" stroke-width="0.7"'; // like map-style.json
        const lines = [];
        for (let lon = -180; lon < 180; lon += 15) {
            lines.push(paint.at(lon, 0, (x) => `<path d="M${x} 0V${paint.height}" ${style}/>`));
        }
        for (let lat = -75; lat <= 75; lat += 15) {
            lines.push(paint.at(0, lat, (x, y) => `<path d="M0 ${y}H${INNER}" ${style}/>`));
        }
        return lines.join('');
    }

    const nth = (values, i) => (Array.isArray(values) ? values[i] : values ?? 1);

    async function drawMap(paint) {
        const shapes = await window.worldMap.shapes;
        const [areas, , dots] = window.worldMap.plot().data;
        const border = areas.marker.line.color;
        const countries = areas.locations.map((name, i) => paint.shape(
            shapes.get(name),
            `fill="${colorAt(areas.colorscale, areas.z[i])}" stroke="${border}" stroke-width="0.8" opacity="${nth(areas.marker.opacity, i)}"`,
        ));
        const circles = dots.lat.map((lat, i) => paint.at(dots.lon[i], lat, (x, y) => (
            `<circle cx="${x}" cy="${y}" r="3.4" fill="${colorAt(dots.marker.colorscale, dots.marker.color[i])}" stroke="${border}" stroke-width="1.2" opacity="${nth(dots.marker.opacity, i)}"/>`
        )));
        const marks = window.mapMarks.shown().map(({ name, features, center, color: outline }) => {
            const outlines = features.map((feature) => (feature.geometry.type === 'Point' ? '' : paint.shape(feature, `fill="none" stroke="${outline}" stroke-width="2.5"`)));
            const label = paint.at(...center, (x, y) => (
                text(name, x, y + 4, { size: 14, weight: 600, anchor: 'middle' }).replace('<text', '<text class="map-name"')
            ));
            return { outline: outlines.join(''), label };
        });
        return [
            `<rect width="${INNER}" height="${paint.height}" fill="${color('sea')}"/>`, gridLines(paint), ...countries,
            ...marks.map(({ outline }) => outline), ...circles, ...marks.map(({ label }) => label),
        ].join('');
    }

    function swatch(fill, label, x, y) {
        return `<rect x="${x}" y="${y - 10}" width="12" height="12" rx="3" fill="${fill}"/>${text(label, x + 19, y)}`;
    }

    // The same colors, limits and counts as the legend on the page.
    function heatLegend(legend, scale) {
        const width = 300;
        const [noData, ...steps] = [scale[0], ...scale.slice(2)];
        const start = steps[1][0];
        const stops = steps.slice(1).map(([place, fill]) => `<stop offset="${(place - start) / (1 - start)}" stop-color="${fill}"/>`).join('');
        const values = [...legend.querySelectorAll('.legend-values span')].map((value) => value.textContent);
        const missing = [...legend.querySelectorAll('.legend-notes span')].find((note) => note.querySelector('.legend-swatch'));
        return {
            height: 62,
            draw: (y) => `<linearGradient id="heat">${stops}</linearGradient>`
                + `<rect x="${PADDING}" y="${y + 18}" width="${width}" height="12" rx="3" fill="url(#heat)"/>`
                + values.map((value, i) => text(value, PADDING + (width / 2) * i, y + 47, { weight: 600, anchor: ['start', 'middle', 'end'][i] })).join('')
                + (missing ? swatch(noData[1], missing.textContent, PADDING + width + 32, y + 29) : ''),
        };
    }

    function matchLegend(areas, dots) {
        const names = new Set();
        [[areas, areas.z], [dots, dots.marker.color]].forEach(([trace, values]) => {
            values.forEach((value, i) => { if (value === 1) names.add(trace.customdata[i][0]); });
        });
        if (!names.size) return [];
        const label = names.size === 1 ? '1 country matches' : `${names.size} countries match`;
        return [{ height: 36, draw: (y) => swatch(areas.colorscale.at(-1)[1], label, PADDING, y + 30) }];
    }

    window.exportImage.sources.map = async () => {
        const map = await window.worldMap.ready;
        const paint = painter(visibleArea(map));
        const drawing = await drawMap(paint);
        const [areas, , dots] = window.worldMap.plot().data;
        const legend = document.getElementById('legend');
        const isHeatmap = legend.childElementCount > 0;
        const search = document.getElementById('country-search').value.trim();
        const highlighted = [window.exportImage.filters(), search && `search for "${search}"`].filter(Boolean).join(' · ');
        const old = legend.querySelector('.legend-old')?.lastChild.textContent;
        const note = isHeatmap ? [
            legend.querySelector('.legend-explanation').textContent,
            `${legend.querySelector('.legend-notes').lastElementChild.textContent}.`.replace(/^\.$/, ''),
            old && `Old data in ${old}: more than five years older than the newest.`,
        ] : [];
        return {
            title: isHeatmap ? legend.querySelector('.legend-title').textContent : 'World map',
            subtitle: highlighted && `Highlighted: ${highlighted}`,
            note: note.filter(Boolean).join(' '),
            width: WIDTH,
            parts: [
                {
                    height: paint.height + 4,
                    draw: (y) => `<svg x="${PADDING}" y="${y}" width="${INNER}" height="${paint.height}">${drawing}</svg>`
                        + `<rect x="${PADDING}" y="${y}" width="${INNER}" height="${paint.height}" fill="none" stroke="${color('line')}"/>`,
                },
                ...(isHeatmap ? [heatLegend(legend, areas.colorscale)] : matchLegend(areas, dots)),
            ],
        };
    };
})();

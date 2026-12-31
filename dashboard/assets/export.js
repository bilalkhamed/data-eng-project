// Downloads a chart or the map as an image that looks like the page: same colors and
// fonts, with a title and a note. export_chart.js and export_map.js say what is in it.
//
// The image is built as an SVG and then drawn to a PNG. Its size does not depend on
// the window, so all downloads match.
(function () {
    const PADDING = 32;
    const SCALE = 3; // sharp enough for print
    const SANS = 'Montserrat, sans-serif';
    const SERIF = "'Crimson Text', Georgia, serif";
    const measure = document.createElement('canvas').getContext('2d');

    const color = (name) => getComputedStyle(document.documentElement).getPropertyValue(`--${name}`).trim();
    const escape = (text) => text.replace(/[&<>"]/g, (letter) => `&#${letter.charCodeAt(0)};`);
    const text = (content, x, y, { font = SANS, size = 12, weight = 400, fill = 'text', anchor = 'start' } = {}) =>
        `<text x="${x}" y="${y}" font-family="${font}" font-size="${size}" font-weight="${weight}" fill="${color(fill)}" text-anchor="${anchor}">${escape(content)}</text>`;

    function wrap(content, font, width) {
        measure.font = font;
        const lines = [''];
        content.split(/\s+/).filter(Boolean).forEach((word) => {
            const longer = `${lines.at(-1)} ${word}`.trim();
            if (measure.measureText(longer).width <= width) lines[lines.length - 1] = longer;
            else lines.push(word);
        });
        return lines.filter(Boolean);
    }

    async function asDataUrl(url) {
        const blob = await (await fetch(url)).blob();
        return new Promise((resolve) => {
            const reader = new FileReader();
            reader.onload = () => resolve(reader.result);
            reader.readAsDataURL(blob);
        });
    }

    // An image cannot use the fonts of the page, so they go inside it.
    let fontRules = null;
    async function fonts() {
        const link = document.querySelector('link[href*="fonts.googleapis.com"]');
        const css = await (await fetch(link.href)).text();
        const rules = [...css.matchAll(/\/\* latin(?:-ext)? \*\/\s*(@font-face \{[^}]*\})/g)].map((match) => match[1]);
        const urls = [...new Set(rules.map((rule) => rule.match(/url\(([^)]+)\)/)[1]))];
        const files = new Map(await Promise.all(urls.map(async (url) => [url, await asDataUrl(url)])));
        return rules.map((rule) => rule.replace(/url\(([^)]+)\)/, (_, url) => `url(${files.get(url)})`)).join('');
    }

    // picture is { title, subtitle, note, width, parts }. Each part is { height, draw },
    // and draw(y) returns SVG that starts at y and PADDING.
    async function compose({ title, subtitle, note, width, parts }) {
        const inner = width - 2 * PADDING;
        const pieces = [];
        let y = PADDING + 22;
        wrap(title, `600 27px ${SERIF}`, inner).forEach((line) => {
            pieces.push(text(line, PADDING, y, { font: SERIF, size: 27, weight: 600, fill: 'title' }));
            y += 28;
        });
        wrap(subtitle, `500 12px ${SANS}`, inner).forEach((line) => {
            pieces.push(text(line, PADDING, y - 4, { weight: 500, fill: 'text-muted' }));
            y += 18;
        });
        parts.forEach(({ height, draw }) => {
            pieces.push(draw(y));
            y += height;
        });
        y += 24;
        wrap(note, `400 11px ${SANS}`, inner).forEach((line) => {
            pieces.push(text(line, PADDING, y, { size: 11, fill: 'text-muted' }));
            y += 16;
        });
        y += 14;
        const name = document.querySelector('.header-title').textContent;
        pieces.push(text(name, width - PADDING, y, { font: SERIF, size: 15, weight: 600, fill: 'title', anchor: 'end' }));
        const height = y + PADDING - 8;

        fontRules ??= await fonts().catch(() => null); // without a connection, similar fonts are used
        // Names of countries get an outline, like in charts.css.
        const style = `${fontRules ?? ''} .textpoint text, .map-name { paint-order: stroke; stroke: ${color('surface')}; stroke-width: 4px; }`
            + " .heatmap-label text[style*='fill: rgb(68, 68, 68)'] { fill: #10201a !important; }";
        const frame = `<rect width="${width}" height="${height}" fill="${color('surface')}"/>`
            + `<rect x="10.5" y="10.5" width="${width - 21}" height="${height - 21}" rx="4" fill="none" stroke="${color('gold')}"/>`;
        const image = `<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}"><style>${style}</style>${frame}${pieces.join('')}</svg>`;
        return { image, height };
    }

    async function toPng(image, width, height) {
        const picture = new Image(width * SCALE, height * SCALE);
        const url = URL.createObjectURL(new Blob([image], { type: 'image/svg+xml' }));
        picture.src = url;
        await picture.decode();
        const canvas = document.createElement('canvas');
        canvas.width = width * SCALE;
        canvas.height = height * SCALE;
        const context = canvas.getContext('2d');
        context.drawImage(picture, 0, 0, canvas.width, canvas.height);
        await new Promise((resolve) => setTimeout(resolve, 150)); // Safari needs a second try for the fonts
        context.drawImage(picture, 0, 0, canvas.width, canvas.height);
        URL.revokeObjectURL(url);
        return new Promise((resolve) => canvas.toBlob(resolve, 'image/png'));
    }

    function save(blob, name) {
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = `${name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '')}.png`;
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 1000);
    }

    window.exportImage = {
        PADDING, SANS, measure, color, text,
        // The filters in words, or nothing without filters.
        filters: () => document.getElementById('filter-summary').textContent,
        sources: {}, // what a button with data-export downloads: name -> function that returns a picture
    };

    document.addEventListener('click', async (event) => {
        const button = event.target.closest?.('[data-export]');
        if (!button) return;
        button.disabled = true;
        try {
            const { sources } = window.exportImage;
            const [source, id] = button.dataset.export.split(':');
            const picture = await sources[source](id);
            const { image, height } = await compose(picture);
            save(await toPng(image, picture.width, height), picture.title);
        } finally {
            button.disabled = false;
        }
    });
})();

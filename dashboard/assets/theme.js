// Switches between light and dark. theme.css and Bootstrap both read
// data-bs-theme from the <html> element.
//
// The map needs a moment to redraw. To avoid a flash, a picture of the old map
// stays on top until the new one is ready. Then the picture fades out while the
// rest of the page changes color.
(function () {
    const MAX_WAIT_MS = 1500;
    const root = document.documentElement;

    function coverWithOldMap() {
        const map = window.worldMap.get();
        const graph = document.getElementById('world-map');
        if (!map || matchMedia('(prefers-reduced-motion: reduce)').matches) return null;
        const source = map.getCanvas();
        const cover = document.createElement('canvas');
        cover.className = 'map-cover';
        cover.width = source.width;
        cover.height = source.height;
        const picture = cover.getContext('2d');
        picture.fillStyle = getComputedStyle(graph).backgroundColor; // the sea
        picture.fillRect(0, 0, cover.width, cover.height);
        map.redraw(); // the map's pixels can only be copied right after drawing
        picture.drawImage(source, 0, 0);
        document.querySelectorAll('.map-cover').forEach((old) => old.remove());
        graph.after(cover);
        return cover;
    }

    // Resolves when Plotly has applied the new colors and the map has drawn them.
    function mapRecolored() {
        const plot = document.querySelector('#world-map .js-plotly-plot');
        const recolored = new Promise((resolve) => {
            plot.once('plotly_afterplot', () => window.worldMap.get().once('idle', resolve));
        });
        const timeout = new Promise((resolve) => setTimeout(resolve, MAX_WAIT_MS));
        return Promise.race([recolored, timeout]);
    }

    let wanted = null; // the theme picked last
    let waitingCover = null; // the picture on top while the new map is drawn

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.theme = {
        async apply(darkMode) {
            const theme = darkMode ? 'dark' : 'light';
            if (theme === wanted) return;
            const firstLoad = wanted === null;
            wanted = theme;
            const mapIsHidden = root.dataset.view === 'charts';
            if (!firstLoad && !mapIsHidden) waitingCover ??= coverWithOldMap();
            const cover = waitingCover;
            if (cover) {
                await mapRecolored();
                if (theme !== wanted || cover !== waitingCover) return; // switched again meanwhile
                waitingCover = null;
                cover.addEventListener('transitionend', () => cover.remove());
                cover.classList.add('fade-out');
            }
            root.setAttribute('data-bs-theme', theme);
            window.mapMarks.redraw();
        },
    };
})();

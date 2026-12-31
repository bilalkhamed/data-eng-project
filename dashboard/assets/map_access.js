// Shared by the scripts that work on the map directly.
(function () {
    const TILE_SIZE = 512; // width of the whole world at zoom 0

    window.worldMap = {
        plot() {
            return document.querySelector('#world-map .js-plotly-plot');
        },
        // Plotly's wrapper around the MapLibre map.
        subplot() {
            return this.plot()?._fullLayout?.map?._subplot;
        },
        // The MapLibre map itself.
        get() {
            return this.subplot()?.map;
        },
        // Country shapes by name.
        shapes: fetch('/assets/countries.geojson')
            .then((response) => response.json())
            .then((geojson) => new Map(geojson.features.map((shape) => [shape.id, shape]))),
        // Resolves once the map has been drawn for the first time.
        ready: new Promise((resolve) => {
            const timer = setInterval(() => {
                const map = window.worldMap.get();
                if (!map?.loaded()) return;
                clearInterval(timer);
                resolve(map);
            }, 50);
        }),
    };

    // The figure's bounds make the world fit the window at first. After that they
    // would keep countries near the edge, such as New Zealand, stuck behind the
    // side panel. So replace them: the map can go around the world, but not
    // zoom out further than one whole world.
    window.worldMap.ready.then((map) => {
        const limitZoom = () => map.setMinZoom(Math.max(0, Math.log2(map.getContainer().clientWidth / TILE_SIZE)));
        limitZoom();
        window.worldMap.startZoom = map.getZoom();
        map.setMaxBounds(null);
        window.addEventListener('resize', limitZoom);
    });
})();

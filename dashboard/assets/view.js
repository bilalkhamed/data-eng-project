// Switches between the map and the charts. charts.css hides the one not in use. The
// map keeps its size and position behind the charts, so it is the same afterwards.
window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.view = {
    show(view) {
        document.documentElement.dataset.view = view;
        window.pageLink.update({ view: view === 'charts' ? view : null });
        window.dash_clientside.tooltip.show(null);
    },
};

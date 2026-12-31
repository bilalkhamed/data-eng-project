// Reacts to the metric the map is colored by.
window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.heatmap = {
    show(metric) {
        const isOn = metric !== 'none';
        window.pageLink.update({ metric: isOn ? metric : null });
        window.mapMarks.setOutlineOnly(isOn);
    },
};

// Keeps the page address in step with what is on screen, so it can be shared.
// It does not add steps to the Back button.
window.pageLink = {
    // values is { country, compare, metric } or some of them. Empty ones are removed.
    update(values) {
        const parameters = new URLSearchParams(window.location.search);
        Object.entries(values).forEach(([name, value]) => {
            if (value) parameters.set(name, value);
            else parameters.delete(name);
        });
        const query = parameters.toString();
        history.replaceState(null, '', query ? `?${query}` : window.location.pathname);
    },
};

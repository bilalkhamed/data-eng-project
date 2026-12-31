// Opens and closes the filters card. It stays open while the map is used, so the
// effect of each filter can be seen, and closes when a country panel opens.
(function () {
    const card = () => document.getElementById('filter-card');
    const button = () => document.getElementById('filter-button');

    function toggle(open) {
        card().classList.toggle('open', open);
        button().setAttribute('aria-expanded', open);
    }

    window.filterCard = { close: () => toggle(false) };

    document.addEventListener('click', (event) => {
        if (event.target.closest?.('#filter-button')) toggle(!card().classList.contains('open'));
    });

    // Runs before the side panel's own handler, so Esc closes one thing at a time.
    document.addEventListener('keydown', (event) => {
        if (event.key !== 'Escape' || !card()?.classList.contains('open')) return;
        if (event.target.id === 'country-search' || document.querySelector('.dash-dropdown-content')) return; // they use Esc too
        toggle(false);
        button().focus();
        event.stopPropagation();
    }, true);
})();

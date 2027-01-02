// Opens, closes and moves the filters card. It stays open while the map is used, so the
// effect of each filter can be seen, and closes when a country panel opens.
(function () {
    const card = () => document.getElementById('filter-card');
    const button = () => document.getElementById('filter-button');

    const GAP = 8; // pixels kept free around the card
    const LOWEST = 240; // height that stays on screen when the card is moved down
    const STEP = 24; // pixels for each press of an arrow key
    const ARROWS = { ArrowLeft: [-STEP, 0], ArrowRight: [STEP, 0], ArrowUp: [0, -STEP], ArrowDown: [0, STEP] };
    const narrow = matchMedia('(max-width: 800px)'); // same width as in filters.css
    const clamp = (value, low, high) => Math.max(low, Math.min(high, value));

    let moved = [0, 0]; // distance from where the card opens
    let drag = null;

    // Moves the card, but keeps it on the screen.
    function moveTo(x, y) {
        const element = card();
        const box = element.getBoundingClientRect();
        const home = [box.left - moved[0], box.top - moved[1]];
        moved = [
            clamp(x, GAP - home[0], innerWidth - GAP - box.width - home[0]),
            clamp(y, GAP - home[1], innerHeight - LOWEST - home[1]),
        ];
        element.style.transform = `translate(${moved[0]}px, ${moved[1]}px)`;
        element.style.maxHeight = `${innerHeight - GAP - home[1] - moved[1]}px`;
    }

    function moveBack() {
        moved = [0, 0];
        card().style.transform = card().style.maxHeight = '';
    }

    function toggle(open) {
        card().classList.toggle('open', open);
        button().setAttribute('aria-expanded', open);
    }

    document.addEventListener('pointerdown', (event) => {
        const top = event.target.closest?.('#filter-top');
        if (!top || event.button !== 0 || narrow.matches || event.target.closest('#filter-close')) return;
        drag = [event.clientX - moved[0], event.clientY - moved[1]];
        top.setPointerCapture(event.pointerId); // keeps the drag when the mouse is over the map
    });
    document.addEventListener('pointermove', (event) => {
        if (drag) moveTo(event.clientX - drag[0], event.clientY - drag[1]);
    });
    ['pointerup', 'pointercancel'].forEach((name) => document.addEventListener(name, () => { drag = null; }));

    window.addEventListener('resize', () => {
        if (narrow.matches) moveBack();
        else if (card()?.classList.contains('open') && moved.some(Boolean)) moveTo(...moved);
    });

    window.filterCard = { close: () => toggle(false) };

    document.addEventListener('click', (event) => {
        if (event.target.closest?.('#filter-button')) toggle(!card().classList.contains('open'));
        if (event.target.closest?.('#filter-close')) {
            toggle(false);
            button().focus();
        }
    });

    document.addEventListener('keydown', (event) => {
        const step = ARROWS[event.key];
        if (!step || event.target.id !== 'filter-move') return;
        event.preventDefault();
        moveTo(moved[0] + step[0], moved[1] + step[1]);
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

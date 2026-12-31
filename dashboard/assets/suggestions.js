// Picking a country from the list under the search box, with the mouse or with
// the arrow keys, Enter and Esc. The text stays, so another match can be picked.
(function () {
    const list = () => document.getElementById('suggestions');
    const input = () => document.getElementById('country-search');
    const options = () => [...list().querySelectorAll('.suggestion')];
    const isOpen = () => document.activeElement === input() && options().length > 0 && !list().classList.contains('dismissed');

    function activate(option) {
        options().forEach((each) => each.setAttribute('aria-selected', each === option));
        if (option) input().setAttribute('aria-activedescendant', option.id);
        else input().removeAttribute('aria-activedescendant');
    }

    const active = () => options().find((option) => option.getAttribute('aria-selected') === 'true');

    function dismiss(dismissed) {
        list().classList.toggle('dismissed', dismissed);
        input().setAttribute('aria-expanded', isOpen());
    }

    function pick(option) {
        // The time makes picking the same country twice count as two picks.
        window.dash_clientside.set_props('picked-suggestion', { data: { name: option.dataset.name, at: Date.now() } });
        dismiss(true);
    }

    function step(by) {
        const all = options();
        activate(all[(all.indexOf(active()) + by + all.length) % all.length]);
    }

    // Runs before the other key handlers, so Esc closes the list and not the panel.
    document.addEventListener('keydown', (event) => {
        if (event.target !== input()) return;
        if (event.key === 'ArrowDown' && !isOpen()) {
            dismiss(false);
            event.preventDefault();
            return;
        }
        if (!isOpen()) return;
        if (event.key === 'ArrowDown') step(1);
        else if (event.key === 'ArrowUp') step(-1);
        else if (event.key === 'Enter' && active()) pick(active());
        else if (event.key === 'Escape') dismiss(true);
        else return;
        event.preventDefault();
        event.stopPropagation();
    }, true);

    document.addEventListener('mousedown', (event) => {
        if (event.target.closest?.('#suggestions')) event.preventDefault(); // keep the cursor in the search box
        else if (event.target === input()) dismiss(false);
    });
    document.addEventListener('click', (event) => {
        const option = event.target.closest?.('.suggestion');
        if (option) pick(option);
    });
    document.addEventListener('mouseover', (event) => {
        const option = event.target.closest?.('.suggestion');
        if (option) activate(option);
    });
    document.addEventListener('input', (event) => { if (event.target === input()) dismiss(false); });

    // Once the page is there: start each new list on its first country.
    const waiting = setInterval(() => {
        if (!list() || !input()) return;
        clearInterval(waiting);
        input().setAttribute('role', 'combobox');
        input().setAttribute('aria-controls', 'suggestions');
        input().setAttribute('aria-expanded', 'false');
        new MutationObserver(() => {
            activate(options()[0]);
            input().setAttribute('aria-expanded', isOpen());
        }).observe(list(), { childList: true });
    }, 50);
})();

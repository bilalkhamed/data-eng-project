// Keyboard shortcuts. The list that people see is in components/shortcuts.py.
(function () {
    const VIEWS = { 1: 'map', 2: 'charts', 3: 'model' };
    const help = () => document.getElementById('shortcuts');
    const searchBox = () => document.getElementById('country-search');
    const view = () => document.documentElement.dataset.view;
    const set = (id, value) => window.dash_clientside.set_props(id, { value });

    function search() {
        const isHidden = view() === 'model';
        if (isHidden) set('view', 'map');
        setTimeout(() => { searchBox().focus(); searchBox().select(); }, isHidden ? 100 : 0); // after the map is back
    }

    function toggleHelp() {
        if (help().open) help().close();
        else help().showModal();
    }

    function clearAll() {
        set('country-search', '');
        set('color-metric', 'none');
        document.getElementById('filter-clear').click();
    }

    // Esc closes one thing at a time, and the cards and panels do that themselves.
    function isAnythingOpen() {
        return document.activeElement === searchBox()
            || document.querySelector('.filter-card.open, .country-panel.open, .dash-dropdown-content') !== null;
    }

    // The key on an English keyboard, so the shortcuts also work with an Arabic one.
    function keyOf({ key, code, shiftKey }) {
        if (key.length > 1 || /^[\x20-\x7e]$/.test(key)) return key.toLowerCase();
        if (code === 'Slash') return shiftKey ? '?' : '/';
        return code.replace(/^(Key|Digit)/, '').toLowerCase();
    }

    // Menus are left out: after choosing a metric, the menu still has the focus.
    const isTyping = (element) => element.matches?.('textarea, [contenteditable=true], input:not([type=radio], [type=checkbox])')
        || element.closest?.('.dash-dropdown-content');

    // On the window, so it runs before the handlers of the cards and panels.
    window.addEventListener('keydown', (event) => {
        if (!help()) return; // still loading
        const key = keyOf(event);
        if (help().open) {
            if (key === '?') toggleHelp();
            event.stopPropagation(); // Esc closes only the help, which the browser does itself
            return;
        }
        if (event.repeat || event.altKey) return;

        const modifier = help().dataset.modifier === 'Cmd' ? event.metaKey : event.ctrlKey;
        if (modifier && key === 'k') search();
        else if (event.metaKey || event.ctrlKey || isTyping(event.target)) return;
        else if (key === 'escape' && view() === 'map' && !isAnythingOpen()) document.getElementById('zoom-reset').click();
        else if (key === '/') search();
        else if (key === '?') toggleHelp();
        else if (VIEWS[key]) set('view', VIEWS[key]);
        else if (key === 'f' && view() !== 'model') document.getElementById('filter-button').click();
        else if (key === 'r' && view() !== 'model') clearAll();
        else return;
        event.preventDefault(); // no "/" in the search box, and no browser search for Ctrl+K
    }, true);

    // Esc also leaves the search box, so the other keys work again.
    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && event.target === searchBox()) searchBox().blur();
    });

    document.addEventListener('click', (event) => {
        if (event.target.closest?.('#shortcuts-open')) toggleHelp();
        // A click next to the menu lands on the dialog itself.
        if (event.target === help() || event.target.closest?.('#shortcuts-close')) help().close();
    });
})();

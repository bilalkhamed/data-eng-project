// Explains a term, such as HDI, when the mouse or the keyboard is on it.
(function () {
    const GAP = 8;
    const card = document.createElement('div');
    card.className = 'explanation';
    card.hidden = true;
    let current = null;

    function show(term) {
        current = term;
        if (!card.isConnected) document.body.append(card);
        card.textContent = term.dataset.explanation;
        card.hidden = false;
        const box = term.getBoundingClientRect();
        const above = box.top - GAP - card.offsetHeight;
        const x = Math.min(box.left, window.innerWidth - card.offsetWidth - GAP);
        const y = above < GAP ? box.bottom + GAP : above;
        card.style.transform = `translate(${Math.max(GAP, x)}px, ${y}px)`;
    }

    function hide() {
        current = null;
        card.hidden = true;
    }

    const termAt = (event) => event.target.closest?.('[data-explanation]');
    document.addEventListener('mouseover', (event) => {
        const term = termAt(event);
        if (term && term !== current) show(term);
        if (!term && current) hide();
    });
    document.addEventListener('focusin', (event) => { if (termAt(event)) show(termAt(event)); });
    document.addEventListener('focusout', hide);
    document.addEventListener('click', (event) => { if (termAt(event)) show(termAt(event)); });
    document.addEventListener('scroll', hide, true); // it would no longer be next to its term
})();

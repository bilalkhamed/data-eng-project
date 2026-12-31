// Fills the country card from the hovered point and keeps it next to the mouse.
(function () {
    const OFFSET = 16;
    const mouse = { x: 0, y: 0 };

    function place() {
        const card = document.getElementById('country-tooltip');
        if (!card || card.hidden) return;
        // Flip to the other side of the mouse when the card would leave the window.
        const flipX = mouse.x + OFFSET + card.offsetWidth > window.innerWidth;
        const flipY = mouse.y + OFFSET + card.offsetHeight > window.innerHeight;
        const x = flipX ? mouse.x - OFFSET - card.offsetWidth : mouse.x + OFFSET;
        const y = flipY ? mouse.y - OFFSET - card.offsetHeight : mouse.y + OFFSET;
        card.style.transform = `translate(${Math.max(0, x)}px, ${Math.max(0, y)}px)`;
    }

    document.addEventListener('mousemove', (event) => {
        mouse.x = event.clientX;
        mouse.y = event.clientY;
        place();
    }, true);

    window.dash_clientside = window.dash_clientside || {};
    window.dash_clientside.tooltip = {
        show(hoverData) {
            const card = document.getElementById('country-tooltip');
            const country = hoverData && hoverData.points[0].customdata;
            if (!country) {
                card.hidden = true;
                return;
            }
            const [name, flagUrl, detail, isOld] = country;
            const flag = document.getElementById('tooltip-flag');
            if (flag.getAttribute('src') !== flagUrl) {
                flag.hidden = true; // stays hidden if there is no flag or it cannot load
                flag.onload = () => { flag.hidden = false; place(); };
                if (flagUrl) flag.src = flagUrl;
                else flag.removeAttribute('src');
            }
            document.getElementById('tooltip-name').textContent = name;
            document.getElementById('tooltip-detail').textContent = detail;
            document.getElementById('tooltip-old').hidden = !isOld;
            card.hidden = false;
            place();
        },
    };
})();

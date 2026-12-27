// Bootstrap and theme.css both read data-bs-theme from the <html> element.
window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.theme = {
    apply(darkMode) {
        document.documentElement.setAttribute('data-bs-theme', darkMode ? 'dark' : 'light');
    },
};

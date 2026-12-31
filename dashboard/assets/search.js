// Clear button: empties the search box and puts the cursor back in it.
window.dash_clientside = window.dash_clientside || {};
window.dash_clientside.search = {
    clear() {
        document.getElementById('country-search').focus();
        return '';
    },
};

"""Recolors the map when the user types in the search box or changes the theme."""
from dash import Input, Output

from ..components.world_map import recolor_map
from ..search import find_countries


def _status_text(query, matches):
    if not (query or '').strip():
        return ''
    if not matches:
        return 'No countries match'
    return '1 country matches' if len(matches) == 1 else f'{len(matches)} countries match'


def register(app):
    @app.callback(
        Output('world-map', 'figure'),
        Output('search-status', 'children'),
        Input('country-search', 'value'),
        Input('dark-mode', 'value'),
    )
    def update_map(query, dark_mode):
        matches = find_countries(query)
        return recolor_map(matches, 'dark' if dark_mode else 'light'), _status_text(query, matches)

"""Recolors the map when the user types in the search box or changes the theme."""
from dash import Input, Output

from ..components.world_map import recolor_map
from ..data import COUNTRIES
from ..search import find_countries


def _status_text(query, matches):
    if not (query or '').strip():
        return ''
    if not matches:
        return 'No countries match'
    return '1 country matches' if len(matches) == 1 else f'{len(matches)} countries match'


def _single_match(matches):
    """Name and position of the only match, or None when there are more or none."""
    if len(matches) != 1:
        return None
    country = COUNTRIES[COUNTRIES['common_name'].isin(matches)].iloc[0]
    return {'name': country['common_name'], 'lat': country['lat'], 'lon': country['long']}


def register(app):
    @app.callback(
        Output('world-map', 'figure'),
        Output('search-status', 'children'),
        Output('single-match', 'data'),
        Input('country-search', 'value'),
        Input('dark-mode', 'value'),
    )
    def update_map(query, dark_mode):
        matches = find_countries(query)
        theme = 'dark' if dark_mode else 'light'
        return recolor_map(matches, theme), _status_text(query, matches), _single_match(matches)

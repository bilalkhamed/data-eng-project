"""Recolors the map when the search, the filters, the metric or the theme changes."""
from dash import Input, Output, ctx, no_update

from ..components.world_map import recolor_map
from ..metrics import METRICS
from ..search import find_countries


def _status_text(query, matches):
    if not (query or '').strip():
        return ''
    if not matches:
        return 'No countries match'
    return '1 country matches' if len(matches) == 1 else f'{len(matches)} countries match'


def _highlighted(found, filtered):
    """Countries that match both the search and the filters. None means that one is not in use."""
    if found is None or filtered is None:
        return filtered if found is None else found
    return [name for name in found if name in filtered]


def register(app):
    @app.callback(
        Output('world-map', 'figure'),
        Output('search-status', 'children'),
        Output('single-match', 'data'),
        Input('country-search', 'value'),
        Input('filtered-countries', 'data'),
        Input('color-metric', 'value'),
        Input('dark-mode', 'value'),
    )
    def update_map(query, filtered, metric, dark_mode):
        matches = find_countries(query)
        if 'country-search.value' in ctx.triggered_prop_ids:
            only_match = matches[0] if len(matches) == 1 else None
        else:
            only_match = no_update  # this is not a new search
        highlighted = _highlighted(matches if (query or '').strip() else None, filtered)
        figure = recolor_map('dark' if dark_mode else 'light', highlighted, METRICS.get(metric))
        return figure, _status_text(query, matches), only_match

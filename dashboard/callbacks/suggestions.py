"""Lists the matching countries under the search box."""
from dash import Input, Output

from ..components.search_bar import suggestion
from ..data import get_country
from ..search import find_countries

MAX_SUGGESTIONS = 7


def register(app):
    @app.callback(
        Output('suggestions', 'children'),
        Input('country-search', 'value'),
        prevent_initial_call=True,
    )
    def suggest(query):
        matches = find_countries(query)
        if len(matches) == 1:  # its panel opens right away, so there is nothing to pick
            return []
        return [suggestion(get_country(name)) for name in matches[:MAX_SUGGESTIONS]]

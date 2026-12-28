"""Chooses a country and fills the side panel with it."""
from dash import ALL, ClientsideFunction, Input, Output, State, ctx, no_update
from dash.exceptions import PreventUpdate

from ..components.country_panel import TABS, panel_header
from ..data import get_country
from ..links import country_from_url, slug


def _chosen_name(clicked, only_match, query_string):
    """The country the user just picked, or None if this was not a pick."""
    source = ctx.triggered_id
    if source == 'world-map':
        return clicked and clicked['points'][0]['customdata'][0]
    if source == 'single-match':
        return only_match
    if isinstance(source, dict):  # a country link in the panel; new links arrive with no clicks
        return source['name'] if ctx.triggered[0]['value'] else None
    return country_from_url(query_string)  # the page just loaded


def register(app):
    @app.callback(
        Output('selected-country', 'data'),
        Output('world-map', 'clickData'),
        Input('world-map', 'clickData'),
        Input('single-match', 'data'),
        Input({'type': 'country-link', 'place': ALL, 'name': ALL}, 'n_clicks'),
        Input('panel-close', 'n_clicks'),
        Input('url', 'search'),
        State('selected-country', 'data'),
    )
    def select_country(clicked, only_match, _links, _close, query_string, current):
        if ctx.triggered_id == 'panel-close':
            return None, no_update
        name = _chosen_name(clicked, only_match, query_string)
        if not name or (current and current['name'] == name):
            raise PreventUpdate
        country = get_country(name)
        selected = {
            'name': name,
            'slug': slug(name),
            'lat': country['lat'],
            'lon': country['long'],
            'from_map': ctx.triggered_id == 'world-map',  # already in view, so no need to fly there
        }
        return selected, None  # forget the click, so the same country can be clicked again

    @app.callback(
        Output('country-panel', 'className'),
        Output('panel-header', 'children'),
        *[Output(f'tab-{tab_id}', 'children') for tab_id, _, _ in TABS],
        Input('selected-country', 'data'),
        prevent_initial_call=True,
    )
    def fill_panel(selected):
        if not selected:  # keep the content while the panel slides away
            return 'country-panel', no_update, *[no_update for _ in TABS]
        country = get_country(selected['name'])
        return 'country-panel open', panel_header(country), *[build(country) for _, _, build in TABS]

    app.clientside_callback(
        ClientsideFunction(namespace='selection', function_name='show'),
        Input('selected-country', 'data'),
        prevent_initial_call=True,
    )

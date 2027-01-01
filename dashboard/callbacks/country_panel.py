"""Chooses a country and fills the side panel with it."""
from dash import ALL, ClientsideFunction, Input, Output, State, ctx, no_update
from dash.exceptions import PreventUpdate

from ..components.charts import CHARTS, MODEL_CHARTS
from ..components.country_panel import TABS, compare_view, panel_header
from ..data import get_country
from ..links import country_from_url, slug


# Everything that can be clicked to choose a country.
CLICKABLE = ['world-map', *(chart.id for chart in CHARTS + MODEL_CHARTS if chart.picks_country)]


def _chosen_name(clicked, only_match, picked, query_string):
    """The country the user just picked, or None if this was not a pick."""
    source = ctx.triggered_id
    if source in CLICKABLE:
        points = clicked[CLICKABLE.index(source)]
        return points and points['points'][0]['customdata'][0]
    if source == 'single-match':
        return only_match
    if source == 'picked-suggestion':
        return picked and picked['name']
    if isinstance(source, dict):  # a country link in the panel; new links arrive with no clicks
        return source['name'] if ctx.triggered[0]['value'] else None
    return country_from_url(query_string)  # the page just loaded


def _for_browser(name, from_map=False):
    """What the browser needs to mark the country and fly to it."""
    country = get_country(name)
    return {
        'name': name,
        'slug': slug(name),
        'lat': country['lat'],
        'lon': country['long'],
        'from_map': from_map,  # already in view, so no need to fly there
    }


def register(app):
    @app.callback(
        Output('selected-country', 'data'),
        *[Output(graph, 'clickData') for graph in CLICKABLE],
        *[Input(graph, 'clickData') for graph in CLICKABLE],
        Input('single-match', 'data'),
        Input('picked-suggestion', 'data'),
        Input({'type': 'country-link', 'place': ALL, 'name': ALL}, 'n_clicks'),
        Input('panel-close', 'n_clicks'),
        Input('url', 'search'),
        State('selected-country', 'data'),
    )
    def select_country(*values):
        clicked = values[:len(CLICKABLE)]
        only_match, picked, _links, _close, query_string, current = values[len(CLICKABLE):]
        if ctx.triggered_id == 'panel-close':
            return None, *[no_update for _ in CLICKABLE]
        name = _chosen_name(clicked, only_match, picked, query_string)
        if not name or (current and current['name'] == name):
            raise PreventUpdate
        # Forget the click, so the same country can be clicked again.
        return _for_browser(name, from_map=ctx.triggered_id == 'world-map'), *[None for _ in CLICKABLE]

    @app.callback(
        Output('compare-with', 'data'),
        Input('compare-toggle', 'n_clicks'),
        Input('selected-country', 'data'),
        Input('url', 'search'),
        State('compare-with', 'data'),
    )
    def start_or_stop_comparing(_clicks, selected, query_string, first):
        if ctx.triggered_id == 'compare-toggle':
            return None if first or not selected else selected
        if ctx.triggered_id == 'url' or not ctx.triggered_id:  # the page just loaded
            name = country_from_url(query_string, 'compare')
            return _for_browser(name) if name and country_from_url(query_string) else no_update
        return no_update if selected else None  # closing the panel ends the comparison

    @app.callback(
        Output('country-panel', 'className'),
        Output('panel-header', 'children'),
        *[Output(f'tab-{tab_id}', 'children') for tab_id, _, _ in TABS],
        Output('compare-view', 'children'),
        Output('compare-toggle', 'children'),
        Input('selected-country', 'data'),
        Input('compare-with', 'data'),
        prevent_initial_call=True,
    )
    def fill_panel(selected, first):
        keep_tabs = [no_update for _ in TABS]
        if not selected:  # keep the content while the panel slides away
            return 'country-panel', no_update, *keep_tabs, no_update, no_update
        country = get_country(selected['name'])
        if first and first['name'] != selected['name']:
            comparison = compare_view(get_country(first['name']), country)
            return 'country-panel open comparing', no_update, *keep_tabs, comparison, 'Stop comparing'
        state, action = ('picking', 'Cancel') if first else ('', 'Compare with another country')
        tabs = [build(country) for _, _, build in TABS]
        return f'country-panel open {state}'.strip(), panel_header(country), *tabs, no_update, action

    app.clientside_callback(
        ClientsideFunction(namespace='selection', function_name='show'),
        Input('selected-country', 'data'),
        Input('compare-with', 'data'),
        prevent_initial_call=True,
    )

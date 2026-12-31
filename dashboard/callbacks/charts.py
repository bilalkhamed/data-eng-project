"""Draws the charts, and switches between them and the map."""
from dash import ClientsideFunction, Input, Output, State, no_update
from dash.exceptions import PreventUpdate

from ..components.charts import CHARTS
from ..components.charts.base import Selection
from ..components.view_switch import CHARTS as CHARTS_VIEW
from ..data import COUNTRIES
from ..links import shows_charts
from ..metrics import METRICS
from ..search import find_countries

FIRST_METRIC = 'hdi'  # used while the map is not colored by a metric


def _selection(filtered, query, column, dark_mode, selected):
    return Selection(
        countries=COUNTRIES if filtered is None else COUNTRIES[COUNTRIES['common_name'].isin(filtered)],
        metric=column if column in METRICS else FIRST_METRIC,
        theme='dark' if dark_mode else 'light',
        matches=frozenset(find_countries(query)) if (query or '').strip() else None,
        selected=selected and selected['name'],
    )


def _register_chart(app, chart):
    @app.callback(
        Output(f'{chart.id}-title', 'children'),
        Output(chart.id, 'figure'),
        Output(f'{chart.id}-note', 'children'),
        Input('view', 'value'),
        Input('filtered-countries', 'data'),
        Input('country-search', 'value'),
        Input('color-metric', 'value'),
        Input('dark-mode', 'value'),
        Input('selected-country', 'data'),
        *[Input(control.id, 'value') for control in chart.controls()],
    )
    def draw(view, filtered, query, column, dark_mode, selected, *choices):
        if view != CHARTS_VIEW:  # nobody sees them, and they are drawn again when the view changes
            raise PreventUpdate
        return chart.build(_selection(filtered, query, column, dark_mode, selected), *choices)

    app.clientside_callback(
        ClientsideFunction(*chart.on_hover),
        Input(chart.id, 'hoverData'),
    )


def register(app):
    for chart in CHARTS:
        _register_chart(app, chart)

    @app.callback(
        Output('scatter-x', 'value'),
        Input('color-metric', 'value'),
        State('scatter-y', 'value'),
        prevent_initial_call=True,
    )
    def follow_metric(column, y):
        """X follows the metric menu and Y stays. A metric against itself would only be a straight line."""
        return column if column in METRICS and column != y else no_update

    app.clientside_callback(
        ClientsideFunction(namespace='correlations', function_name='openPair'),
        Output('scatter-x', 'value', allow_duplicate=True),
        Output('scatter-y', 'value', allow_duplicate=True),
        Output('chart-correlations', 'clickData'),
        Input('chart-correlations', 'clickData'),
        prevent_initial_call=True,
    )

    @app.callback(
        Output('view', 'value'),
        Input('url', 'search'),
    )
    def open_link(query_string):
        return CHARTS_VIEW if shows_charts(query_string) else no_update

    app.clientside_callback(
        ClientsideFunction(namespace='view', function_name='show'),
        Input('view', 'value'),
    )

"""Shows the legend of the chosen metric, and keeps the metric in the page address."""
from dash import ClientsideFunction, Input, Output, no_update

from ..components.legend import legend_content
from ..links import metric_from_url
from ..metrics import METRICS


def register(app):
    @app.callback(
        Output('legend', 'children'),
        Input('color-metric', 'value'),
        prevent_initial_call=True,
    )
    def fill_legend(column):
        metric = METRICS.get(column)
        return legend_content(metric) if metric else []

    @app.callback(
        Output('color-metric', 'value'),
        Input('url', 'search'),
    )
    def open_link(query_string):
        return metric_from_url(query_string) or no_update

    app.clientside_callback(
        ClientsideFunction(namespace='heatmap', function_name='show'),
        Input('color-metric', 'value'),
        prevent_initial_call=True,
    )

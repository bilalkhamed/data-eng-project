"""Menu that chooses the metric for the colors of the map and for the charts."""
import dash_bootstrap_components as dbc
from dash import html

from ..metrics import METRICS

NO_METRIC = 'none'


def metric_picker():
    options = [{'label': 'Nothing', 'value': NO_METRIC}]
    options += [{'label': metric.label, 'value': column} for column, metric in METRICS.items()]
    return html.Div(
        [
            html.Label([html.Span('Color by', className='only-map'), html.Span('Metric', className='only-charts')], htmlFor='color-metric', className='picker-label'),
            dbc.Select(id='color-metric', options=options, value=NO_METRIC, class_name='picker-select'),
        ],
        className='metric-picker',
    )

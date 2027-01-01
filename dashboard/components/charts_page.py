"""The page with the charts, on top of the map. assets/charts.css styles it."""
import dash_bootstrap_components as dbc
from dash import dcc, html

from ..config import REGION_COLORS
from ..metrics import METRICS
from .charts import CHARTS
from .charts.base import Switch, empty_figure


def region_legend():
    """One legend for all the charts, because a region has the same color in each of them."""
    return html.Div(
        [
            html.Span(
                [
                    *(html.Span(style={'background': colors[region]}, className=f'region-dot only-{theme}')
                      for theme, colors in REGION_COLORS.items()),
                    region,
                ],
                className='region-name',
            )
            for region in REGION_COLORS['light']
        ],
        className='region-legend',
    )


def _control(control):
    if isinstance(control, Switch):
        return dbc.Switch(id=control.id, label=control.label, value=control.value, class_name='chart-switch')
    return html.Div(
        [
            html.Label(control.label, htmlFor=control.id, className='chart-menu-label'),
            dbc.Select(
                id=control.id, value=control.value, class_name='chart-menu',
                options=[{'label': metric.label, 'value': column} for column, metric in METRICS.items()],
            ),
        ],
        className='chart-menu-field',
    )


def _export_button(chart):
    """assets/export.js and export_chart.js make the image."""
    label = 'Download this chart as an image'
    return html.Button(
        html.Span(className='control-icon icon-download'), type='button', className='export-button', title=label,
        **{'aria-label': label, 'data-export': f'chart:{chart.id}'},
    )


def chart_card(chart):
    controls = [_control(control) for control in chart.controls()]
    return html.Section(
        [
            html.Div(
                [
                    html.H2(id=f'{chart.id}-title', className='chart-title'),
                    html.Div(controls, className='chart-controls') if controls else None,
                    _export_button(chart),
                ],
                className='chart-top',
            ),
            dcc.Graph(
                id=chart.id, figure=empty_figure(''), clear_on_unhover=True, responsive=True,
                config={'displayModeBar': False}, className='chart',
            ),
            html.P(id=f'{chart.id}-note', className='chart-note'),
            html.P(chart.hint, className='chart-note chart-hint') if chart.hint else None,
        ],
        className=f'chart-card card-{chart.name}',
        **{'aria-labelledby': f'{chart.id}-title'},
    )


def _model_banner():
    return html.Div(
        [
            html.Div([
                html.H2('Can we predict happiness?', className='chart-title'),
                html.P('See how well a model guesses the happiness score of each country, and what it looks at.'),
            ]),
            html.Button('Open the model →', id='model-open', type='button', className='model-link'),
        ],
        className='model-banner',
    )


def charts_page():
    return html.Main(
        [region_legend(), html.Div([chart_card(chart) for chart in CHARTS], className='chart-grid'), _model_banner()],
        id='charts-page',
        className='charts-page',
    )

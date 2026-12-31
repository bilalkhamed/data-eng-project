"""Overview tab: description, indicators and comparison with the subregion and the world."""
from dash import html

from ...data import COMPARED_METRICS
from ...formatting import is_missing, ordinal
from ...metrics import METRICS
from ..old_data import old_data_badge
from .parts import facts, metric_rows, section

COUNTS_NOTE = (
    'Note Totals differ because each ranking only includes countries with data for that metric. '
)


def _comparison(country, metric, scope):
    """Where the country stands in its subregion or in the world, from the z-score and rank.

    scope is 'subregion' or 'world', the middle part of the column names.
    """
    label = METRICS[metric].label
    if is_missing(country[metric]):
        return html.Div([html.Div([html.Span(label), html.Span('No data', className='is-missing')], className='compare-top')])
    peers = int(country[f'{metric}_{scope}_peers'])
    z = country[f'{metric}_{scope}_z']
    if is_missing(z):
        detail = f'The only one with data in its {scope}'
    elif abs(z) < 0.1:
        detail = 'About average for the world' if scope == 'world' else 'About average for its subregion'
    else:
        detail = f"{abs(z):.1f} standard deviations {'above' if z > 0 else 'below'} the {scope} average"
    share = country[f'{metric}_{scope}_rank'] * 100
    return html.Div(
        [
            html.Div(
                [html.Span([label, old_data_badge() if METRICS[metric].is_old(country) else None]), html.Strong(f"{ordinal(int(country[f'{metric}_{scope}_position']))} of {peers}")],
                className='compare-top',
            ),
            html.Div(html.Div(style={'width': f'{share:.0f}%'}, className='compare-fill'), className='compare-track'),
            html.Div(detail, className='compare-detail'),
        ],
        className='compare',
    )


def build(country):
    return [
        html.P(country['long_description'], className='panel-description'),
        section('Indicators', facts(metric_rows(country))),
        section(f"Compared with {country['subregion']}", *[_comparison(country, metric, 'subregion') for metric in COMPARED_METRICS]),
        section('Compared with the world', *[_comparison(country, metric, 'world') for metric in COMPARED_METRICS]),
        html.P(COUNTS_NOTE, className='compare-note'),
    ]

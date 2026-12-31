"""Legend of the heatmap: what the colors mean. assets/heat.css styles it."""
from dash import html

from ..config import HEAT_COLORS, NO_DATA_COLORS
from ..data import COUNTRIES
from ..heat import scale_of
from .old_data import old_data_badge


def legend():
    return html.Div(id='legend', className='legend', role='region', **{'aria-label': 'Map legend'})


def _color_bar(theme):
    """Both themes are drawn, and the page shows the one it needs."""
    return html.Div(style={'background': f"linear-gradient(to right, {', '.join(HEAT_COLORS[theme])})"}, className=f'legend-bar only-{theme}')


def _swatch(theme):
    return html.Span(style={'background': NO_DATA_COLORS[theme]}, className=f'legend-swatch only-{theme}')


def _years(metric):
    if not metric.year_column:
        return ''
    years = COUNTRIES[metric.year_column].dropna().astype(int)
    first, last = years.min(), years.max()
    return f'Data from {first}' if first == last else f'Data from {first} to {last}'


def legend_content(metric):
    scale = scale_of(metric)
    low, middle, high = (metric.rounded_text(value) for value in (scale.low, scale.middle, scale.high))
    missing = int(COUNTRIES[metric.column].isna().sum())
    notes = [_years(metric), 'Log scale' if metric.log_scale else '']
    old = sum(metric.is_old(row) for _, row in COUNTRIES.iterrows())
    return [
        html.H2(metric.label, className='legend-title'),
        html.P(metric.explanation, className='legend-explanation'),
        _color_bar('light'),
        _color_bar('dark'),
        html.Div(
            [
                html.Span(f'≤ {low}' if scale.below else low),
                html.Span(middle),
                html.Span(f'≥ {high}' if scale.above else high),
            ],
            className='legend-values',
        ),
        html.Div(
            [
                html.Span([_swatch('light'), _swatch('dark'), f'No data ({missing})']) if missing else None,
                html.Span('. '.join(note for note in notes if note)),
            ],
            className='legend-notes',
        ),
        html.Div([old_data_badge(), f'{old} countries'], className='legend-old') if old else None,
    ]

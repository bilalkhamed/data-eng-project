"""Scatter plot: two metrics against each other, one dot per country, with an optional trend line."""
import plotly.graph_objects as go

from ...metrics import METRICS
from ...trend import fit
from .base import (
    Menu, Switch, axis_title, count, empty_figure, figure, hover_data, metric_axis, rings, see_through, split_by_data,
)

MIN_FOR_CORRELATION = 5


def controls():
    return [
        Menu('scatter-x', 'Across (X)', 'gdp_per_capita_ppp'),
        Menu('scatter-y', 'Up (Y)', 'life_expectancy'),
        Switch('scatter-trend', 'Trend line'),
    ]


def _strength(correlation):
    size = abs(correlation)
    if size < 0.2:
        return 'almost none'
    direction = 'they rise together' if correlation > 0 else 'one rises as the other falls'
    return f"{'weak' if size < 0.4 else 'moderate' if size < 0.7 else 'strong'}, {direction}"


def _correlation(countries, x, y):
    """Compares ranks (Spearman), so a few huge countries do not decide the result."""
    if x == y or len(countries) < MIN_FOR_CORRELATION or min(countries[x].nunique(), countries[y].nunique()) < 2:
        return ''
    value = countries[x].rank().corr(countries[y].rank())
    return f'Rank correlation {value:.2f} ({_strength(value)}).'


def _error_text(trend, metric):
    if metric.log_scale:
        return f'×/÷ {trend.error:.1f}'
    return f'±{metric.format(trend.error)}'


def _trend_traces(selection, trend):
    band = go.Scatter(
        x=[*trend.x, *trend.x[::-1]], y=[*trend.upper, *trend.lower[::-1]], mode='lines', line=dict(width=0),
        fill='toself', fillcolor=see_through(selection.ring, 0.1), hoverinfo='skip',
    )
    line = go.Scatter(x=trend.x, y=trend.y, mode='lines', line=dict(color=selection.ring, width=2), hoverinfo='skip')
    return [band, line]


def _trend_label(trend, metric):
    """In the corner that the line leaves empty."""
    return dict(
        text=f'<b>R² {trend.r_squared:.2f}</b><br>Typical error {_error_text(trend, metric)}',
        x=0.99, y=0.03 if trend.rising else 0.97, xref='paper', yref='paper', xanchor='right',
        yanchor='bottom' if trend.rising else 'top', align='right', showarrow=False,
    )


def _trend_note(trend, metric, total):
    scale = ' (on its log scale)' if metric.log_scale else ''
    error = f'a factor of {trend.error:.1f}' if metric.log_scale else metric.format(trend.error)
    return (
        f'The line explains {trend.r_squared:.0%} of the differences in {metric.label}{scale}. It is typically off by '
        f'{error}, shown as the shaded band, which holds {trend.inside} of the {total} countries.'
    )


def build(selection, x, y, with_trend=False):
    title = 'Compare two metrics'
    countries, left_out = split_by_data(selection.countries, *{x, y})
    if countries.empty:
        return title, empty_figure(), left_out
    marked = selection.marked(countries)
    dots = go.Scatter(
        x=countries[x].tolist(),
        y=countries[y].tolist(),
        mode='markers',
        marker=dict(
            size=10, color=selection.colors(countries), opacity=selection.opacities(countries, 0.8),
            line=dict(width=0),
        ),
        customdata=hover_data(countries, *dict.fromkeys([x, y])),
        hoverinfo='none',
    )
    trend, trend_note = None, ''
    if with_trend and x != y:
        trend = fit(countries[x], countries[y], METRICS[x].log_scale, METRICS[y].log_scale)
        trend_note = _trend_note(trend, METRICS[y], len(countries)) if trend else 'Too few countries for a trend line.'
    chart = figure(
        [*(_trend_traces(selection, trend) if trend else []), dots, rings(selection, marked[x].tolist(), marked[y].tolist(), marked['common_name'].tolist(), 16)],
        xaxis=metric_axis(x, title=dict(text=axis_title(x), standoff=20), ticklabelstandoff=8, automargin=True),
        yaxis=metric_axis(y, title=dict(text=axis_title(y), standoff=20), ticklabelstandoff=8, automargin=True),
        export_title=f'{METRICS[y].label} and {METRICS[x].label}',
        annotations=[_trend_label(trend, METRICS[y])] if trend else [],
        uirevision=f'{x} {y}',  # keep the zoom until another metric is chosen
    )
    return title, chart, f'{count(countries)}. {_correlation(countries, x, y)} {trend_note} {left_out}'

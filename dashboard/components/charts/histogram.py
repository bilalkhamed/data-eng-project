"""Histogram: how many countries have a value in each range of the metric."""
import numpy as np
import plotly.graph_objects as go

from ...config import REGION_COLORS
from ...metrics import METRICS
from .base import axis_title, count, empty_figure, figure, split_by_data

MAX_BARS = 20
MAX_LISTED = 6  # countries named on the hover card
SHORT_UNITS = [(1e12, 'T'), (1e9, 'B'), (1e6, 'M')]


def _step(width, choices):
    """The smallest step, out of choices times a power of ten, that is at least width."""
    power = 10.0 ** np.floor(np.log10(width))
    return next(choice * power for choice in (*choices, 10) if choice * power >= width * 0.999)


def _edges(values, is_log):
    """Equal ranges with round limits. On a log scale values are logarithms, with whole numbers of ranges per power of ten."""
    spread = np.ptp(values)
    if is_log:
        step = next(step for step in (0.25, 0.5, 1) if spread / step < MAX_BARS - 1 or step == 1)
    else:
        step = _step(spread / (MAX_BARS - 2) if spread else abs(values[0]) / 10 or 1, (1, 2, 5))
    first, last = np.floor(values.min() / step + 1e-9), np.floor(values.max() / step + 1e-9) + 1
    return np.arange(first, last + 1) * step


def _tick(value, metric):
    prefix = getattr(metric.format, 'keywords', {}).get('prefix', '')
    for size, letter in SHORT_UNITS:
        if value >= size:
            return f'{prefix}{value / size:g}{letter}'
    text = f'{value:,.6f}'.rstrip('0').rstrip('.')  # 1,000 or 0.001
    return prefix + text


def _names(names):
    listed = ', '.join(names[:MAX_LISTED])
    return f'{listed} and {len(names) - MAX_LISTED} more' if len(names) > MAX_LISTED else listed


def _axis(metric, edges):
    axis = dict(
        title=dict(text=axis_title(metric.column), standoff=20), ticklabelstandoff=8, automargin=True,
        fixedrange=True, showgrid=False, zeroline=False,
    )
    if metric.log_scale:  # the positions are logarithms, so write the real values
        powers = np.arange(np.ceil(edges[0]), np.floor(edges[-1]) + 1)
        return axis | dict(tickvals=powers.tolist(), ticktext=[_tick(10.0 ** power, metric) for power in powers])
    return axis | dict(ticksuffix='%' if metric.column.endswith('_pct') else '')


def build(selection):
    metric = METRICS[selection.metric]
    title = f'Spread of {metric.label}'
    countries, left_out = split_by_data(selection.countries, metric.column)
    if countries.empty:
        return title, empty_figure(), left_out
    values = countries[metric.column].to_numpy(dtype=float)
    values = np.log10(values) if metric.log_scale else values
    edges = _edges(values, metric.log_scale)
    countries = countries.assign(bar=np.clip(np.searchsorted(edges, values + 1e-9, side='right') - 1, 0, len(edges) - 2))
    if metric.log_scale:
        limits = [_tick(float(f'{10 ** edge:.2g}'), metric) for edge in edges]
    else:
        limits = [metric.rounded_text(edge) for edge in edges]
    middles, width = (edges[:-1] + edges[1:]) / 2, edges[1] - edges[0]
    totals = countries['bar'].value_counts()

    bars = []
    for region in sorted(countries['region'].unique()):
        groups = countries[countries['region'] == region].groupby('bar')['common_name'].apply(list)
        bars.append(go.Bar(
            x=middles[groups.index].tolist(),
            y=[len(names) for names in groups],
            width=width * 0.94,
            marker=dict(color=REGION_COLORS[selection.theme][region], line=dict(width=0)),
            customdata=[  # the order used by assets/tooltip.js
                [f'{limits[bar]} to {limits[bar + 1]}', '',
                 f'{region}\n{len(names)} of the {count(countries[countries["bar"] == bar])} here\n{_names(names)}', False]
                for bar, names in groups.items()
            ],
            hoverinfo='none',
        ))

    marked = selection.marked(countries).groupby('bar')['common_name'].apply(list)
    names = go.Scatter(
        x=middles[marked.index].tolist(), y=[int(totals[bar]) for bar in marked.index],
        text=[_names(found) for found in marked], mode='markers+text', textposition='top center',
        textfont=dict(size=12, weight=600),
        marker=dict(symbol='triangle-down', size=10, color=selection.ring, standoff=0), hoverinfo='skip', cliponaxis=False,
    )
    median = float(np.median(countries[metric.column]))
    place = np.log10(median) if metric.log_scale else median
    chart = figure(
        [*bars, names],
        barmode='stack',
        xaxis=_axis(metric, edges),
        yaxis=dict(
            title=dict(text='Countries', standoff=20), ticklabelstandoff=8, automargin=True, fixedrange=True,
            zeroline=False, rangemode='tozero', range=[0, int(totals.max()) * 1.2], tickformat='d',
            dtick=1 if totals.max() < 5 else None,
        ),
        shapes=[dict(
            type='line', x0=place, x1=place, y0=0, y1=1, yref='paper', line=dict(color=selection.ring, width=1.5, dash='dot'),
        )],
        annotations=[dict(
            text=f'Median {metric.rounded_text(median)}', x=place, y=1, yref='paper', showarrow=False,
            xanchor='left' if place < (edges[0] + edges[-1]) / 2 else 'right', yanchor='top', xshift=6 if place < (edges[0] + edges[-1]) / 2 else -6,
        )],
    )
    return title, chart, f'{count(countries)}. Half of them are below the median and half above. {left_out}'

"""Bar chart: the countries with the highest and the lowest values of the metric."""
import pandas as pd
import plotly.graph_objects as go

from ...metrics import METRICS
from .base import count, empty_figure, figure, hover_data

SIDE = 10  # countries at each end
LETTER_WIDTH = 7.5  # pixels, to leave room for the values next to the bars


def _groups(ranked, marked):
    """(heading, countries) from top to bottom. Marked countries from the middle get their own group."""
    if len(ranked) <= 2 * SIDE:
        return [('Highest to lowest', ranked)]
    middle = ranked.iloc[SIDE:-SIDE]
    chosen = middle[middle['common_name'].isin(marked['common_name'])]
    groups = [(f'Highest {SIDE}', ranked.head(SIDE)), ('In between', chosen), (f'Lowest {SIDE}', ranked.tail(SIDE))]
    return [(heading, countries) for heading, countries in groups if not countries.empty]


def build(selection):
    metric = METRICS[selection.metric]
    title = f'Highest and lowest: {metric.label}'
    has_data = selection.countries[metric.column].notna()
    left_out = f'{int((~has_data).sum())} without data left out.' if not has_data.all() else ''
    ranked = selection.countries[has_data].sort_values([metric.column, 'common_name'], ascending=[False, True])
    if ranked.empty:
        return title, empty_figure(), left_out
    ranked = ranked.assign(rank=ranked[metric.column].rank(ascending=False, method='min').astype(int))

    rows, headings, places, place = [], [], [], 0
    for heading, countries in _groups(ranked, selection.marked(ranked)):
        headings.append((place, heading))
        places += range(place + 1, place + 1 + len(countries))
        place += len(countries) + 1
        rows.append(countries)
    shown = pd.concat(rows)
    marked = shown['common_name'].isin(selection.marked(shown)['common_name'])
    bars = go.Bar(
        x=shown[metric.column].tolist(),
        y=places,
        orientation='h',
        width=0.72,
        marker=dict(
            color=selection.colors(shown), opacity=selection.opacities(shown),
            line=dict(color=selection.ring, width=[2 if is_marked else 0 for is_marked in marked]),
        ),
        text=[metric.rounded_text(value) for value in shown[metric.column]],
        textposition='outside',
        cliponaxis=False,
        customdata=hover_data(shown, metric.column),
        hoverinfo='none',
    )
    names = [
        f'<b>{country.rank}. {country.common_name}</b>' if is_marked else f'{country.rank}. {country.common_name}'
        for country, is_marked in zip(shown.itertuples(), marked)
    ]
    # Bars start at zero, or their lengths would mislead.
    low, high = min(0, shown[metric.column].min()), max(0, shown[metric.column].max())
    room = 10 + LETTER_WIDTH * max(len(text) for text in bars.text)
    chart = figure(
        [bars],
        xaxis=dict(visible=False, fixedrange=True, range=[low, high if high > low else low + 1]),
        yaxis=dict(
            tickvals=places, ticktext=names, range=[place, -0.6], fixedrange=True, automargin=True,
            showgrid=False, zeroline=False, ticklabelstandoff=round(room) if low < 0 else 6,
        ),
        annotations=[
            dict(text=f'<b>{heading}</b>', x=0, xref='paper', y=y, showarrow=False, xanchor='left')
            for y, heading in headings
        ],
        barcornerradius=4,
        export_height=60 + 26 * place,
        margin=dict(r=room),
    )
    return title, chart, f'Ranked among {count(ranked)}. {left_out}'

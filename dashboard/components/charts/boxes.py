"""Box plot: how the metric is spread within each region."""
import plotly.graph_objects as go

from ...config import REGION_COLORS
from ...metrics import METRICS
from .base import axis_title, count, empty_figure, figure, hover_data, metric_axis, rings, see_through, split_by_data

BOX_WIDTH = 0.7
DOTS_WIDTH = 0.5
MIN_PLACES = 4  # keeps the boxes narrow when the filters leave only a few regions
GOLDEN_RATIO = 0.618034  # spreads the dots evenly, and the same way every time


def build(selection):
    metric = METRICS[selection.metric]
    title = f'{metric.label} by region'
    countries, left_out = split_by_data(selection.countries, metric.column)
    if countries.empty:
        return title, empty_figure(), left_out
    countries = countries.sort_values(metric.column)
    regions = sorted(countries['region'].unique())
    order = countries.groupby('region').cumcount()
    places = countries['region'].map(regions.index) + ((order * GOLDEN_RATIO) % 1 - 0.5) * DOTS_WIDTH
    medians = countries.groupby('region')[metric.column].median()

    boxes = [
        go.Box(
            x=[place] * int((countries['region'] == region).sum()),
            y=countries.loc[countries['region'] == region, metric.column].tolist(),
            width=BOX_WIDTH,
            boxpoints=False,
            fillcolor=see_through(REGION_COLORS[selection.theme][region], 0.16),
            line=dict(color=REGION_COLORS[selection.theme][region], width=2),
            hoverinfo='skip',
        )
        for place, region in enumerate(regions)
    ]
    dots = go.Scatter(
        x=places.tolist(),
        y=countries[metric.column].tolist(),
        mode='markers',
        marker=dict(size=8, color=selection.colors(countries), opacity=selection.opacities(countries, 0.6), line=dict(width=0)),
        customdata=hover_data(countries, metric.column),
        hoverinfo='none',
    )
    marked = selection.marked(countries)
    side_room = 0.6 + max(0, MIN_PLACES - len(regions)) / 2
    chart = figure(
        [*boxes, dots, rings(selection, places[marked.index].tolist(), marked[metric.column].tolist(), marked['common_name'].tolist(), 14)],
        xaxis=dict(
            tickvals=list(range(len(regions))),
            ticktext=[f'<b>{region}</b><br>{metric.rounded_text(medians[region])}' for region in regions],
            range=[-side_room, len(regions) - 1 + side_room], fixedrange=True, showgrid=False, zeroline=False, automargin=True,
        ),
        yaxis=metric_axis(metric.column, title=dict(text=axis_title(metric.column), standoff=20), ticklabelstandoff=8, fixedrange=True, automargin=True),
    )
    note = 'The line in each box is the median, written under the region. The box holds the middle half of its countries.'
    return title, chart, f'{note} {count(countries)}. {left_out}'

"""Correlation heatmap: how closely every pair of metrics moves together."""
import plotly.graph_objects as go

from ...config import CORRELATION_COLORS
from ...metrics import METRICS
from .base import count, empty_figure, figure

MIN_COUNTRIES = 5  # a correlation of fewer countries means little

# The full names would leave little room for the squares. The hover card has them.
SHORT_NAMES = {
    'population': 'Population', 'population_density': 'Density', 'gdp_ppp': 'GDP', 'gdp_per_capita_ppp': 'GDP/person',
    'hdi': 'HDI', 'happiness_score': 'Happiness', 'life_expectancy': 'Life exp.', 'internet_users_pct': 'Internet',
    'urban_population_pct': 'Urban', 'gini': 'Gini', 'development_index': 'Dev. index',
}


def _name(column):
    return SHORT_NAMES.get(column, METRICS[column].label)


# Explains the colors, in the corner that the squares leave empty.
COLOR_SCALE = dict(
    x=1, xanchor='right', y=1, yanchor='top', len=0.4, thickness=12, outlinewidth=0,
    tickvals=[-0.94, 0, 0.94], ticktext=['Negative', 'Zero', 'Positive'],  # just inside the ends of the bar
    ticks='outside', ticklen=8, tickcolor='rgba(0,0,0,0)', tickfont_size=11,  # invisible ticks, for the space
)


def build(selection):
    title = 'Correlation Heatmap'
    columns = list(METRICS)
    values = selection.countries[columns].astype(float)
    # Ranks (Spearman), like the scatter plot, so a few huge countries do not decide the result.
    correlations = values.corr(method='spearman', min_periods=MIN_COUNTRIES)
    if correlations.isna().all(axis=None):
        return title, empty_figure('Too few countries to compare'), ''

    # Each pair once: the other half would repeat it.
    across, down = columns[:-1], columns[1:]
    squares, hover = [], []
    for row, second in enumerate(down):
        shown = across[:row + 1]
        numbers = [correlations.at[second, first] for first in shown]
        squares.append([None if number != number else round(number, 2) for number in numbers] + [None] * (len(across) - len(shown)))
        hover.append([
            [f'{METRICS[first].label} and {METRICS[second].label}', '',
             f'Rank correlation {number:.2f}\n{count(values[[first, second]].dropna())} with both', False, first, second]
            if number == number else None
            for first, number in zip(shown, numbers)
        ] + [None] * (len(across) - len(shown)))

    ramp = CORRELATION_COLORS[selection.theme]
    squares_trace = go.Heatmap(
        x=list(range(len(across))), y=list(range(len(down))), z=squares, customdata=hover,
        zmin=-1, zmax=1, colorscale=[[i / (len(ramp) - 1), color] for i, color in enumerate(ramp)],
        colorbar=COLOR_SCALE, xgap=2, ygap=2, texttemplate='%{z:.2f}', hoverinfo='none', hoverongaps=False,
    )
    shared = dict(fixedrange=True, showgrid=False, zeroline=False, automargin=True, ticks='')
    chart = figure(
        [squares_trace],
        xaxis=dict(tickvals=list(range(len(across))), ticktext=[_name(column) for column in across], tickangle=-40, **shared),
        yaxis=dict(
            tickvals=list(range(len(down))), ticktext=[_name(column) for column in down],
            autorange='reversed', ticklabelstandoff=6, **shared,
        ),
        export_height=560,
    )
    note = (
        'Rank correlation: 1 means two metrics rise together, -1 means one rises as the other falls, and 0 means no '
        'relation. HDI and the development index are calculated from some of the others, so high numbers there are '
        'expected.'
    )
    return title, chart, note

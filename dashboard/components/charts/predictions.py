"""The model's output: the predicted happiness score of every country against the actual one."""
import plotly.graph_objects as go

from ...model import PREDICTED
from .base import figure, hover_data, rings

ACTUAL = 'happiness_score'
CLOSE = 0.05  # a smaller difference than this is called "as predicted"


def _comparison(difference):
    if abs(difference) < CLOSE:
        return 'As predicted'
    return f"{abs(difference):.1f} points {'happier' if difference > 0 else 'less happy'} than predicted"


def _hover(countries):
    return [
        [name, flag, f'{text}\nPredicted: {predicted:.2f}\n{_comparison(actual - predicted)}', is_old]
        for (name, flag, text, is_old), predicted, actual
        in zip(hover_data(countries, ACTUAL), countries['predicted'], countries[ACTUAL])
    ]


def build(selection):
    title = 'Predicted and actual happiness'
    countries = selection.countries.assign(predicted=selection.countries['common_name'].map(PREDICTED))
    countries = countries[countries['predicted'].notna()]
    marked = selection.marked(countries)
    dots = go.Scatter(
        x=countries['predicted'].tolist(), y=countries[ACTUAL].tolist(), mode='markers',
        marker=dict(
            size=10, color=selection.colors(countries), opacity=selection.opacities(countries, 0.8), line=dict(width=0),
        ),
        customdata=_hover(countries), hoverinfo='none',
    )
    ends = [countries['predicted'].min() - 0.2, countries['predicted'].max() + 0.2]
    perfect = go.Scatter(x=ends, y=ends, mode='lines', line=dict(color=selection.ring, width=1.5, dash='dash'), hoverinfo='skip')
    axis = dict(zeroline=False, ticklabelstandoff=8, automargin=True, dtick=1)
    corner = dict(xref='paper', yref='paper', showarrow=False)
    chart = figure(
        [perfect, dots, rings(selection, marked['predicted'].tolist(), marked[ACTUAL].tolist(), marked['common_name'].tolist(), 16)],
        xaxis=dict(title=dict(text='Predicted score', standoff=20), **axis),
        yaxis=dict(title=dict(text='Actual score', standoff=20), **axis),
        annotations=[
            dict(text='<b>Happier than predicted</b>', x=0.01, y=0.99, xanchor='left', yanchor='top', **corner),
            dict(text='<b>Less happy than predicted</b>', x=0.99, y=0.01, xanchor='right', yanchor='bottom', **corner),
        ],
        uirevision='predictions',  # keep the zoom
    )
    return title, chart, (
        'One dot per country, from the best model. On the dashed line, the prediction is exactly right. The farther a '
        'country is from the line, the bigger the miss.'
    )

"""Bar chart that compares the models."""
import plotly.graph_objects as go

from ...config import CORRELATION_COLORS, NO_DATA_COLORS
from ...model import SCORES
from .base import figure


def _hover(score):
    return [
        score.model, '',
        f'Explains {max(score.r2, 0):.0%} of the differences\nAverage error: {score.average_error:.2f} points\nRMSE: {score.rmse:.2f} points',
        False,
    ]


def build(selection):
    accent, gray = CORRELATION_COLORS[selection.theme][-1], NO_DATA_COLORS[selection.theme]
    bars = go.Bar(
        # Just below zero is drawn as zero, or its label would cover the model's name.
        x=[max(score.r2, 0) for score in SCORES],
        y=[f'<b>{score.model}</b>' if score.is_winner else score.model for score in SCORES],
        orientation='h',
        width=0.62,
        marker_color=[accent if score.is_winner else gray for score in SCORES],
        text=[f'{score.r2:.3f}' for score in SCORES],
        textposition='outside',
        cliponaxis=False,
        customdata=[_hover(score) for score in SCORES],
        hoverinfo='none',
    )
    chart = figure(
        [bars],
        xaxis=dict(visible=False, fixedrange=True, range=[0, max(bars.x)]),
        yaxis=dict(autorange='reversed', fixedrange=True, automargin=True, showgrid=False, zeroline=False, ticklabelstandoff=14),
        barcornerradius=4,
        export_height=300,
        margin=dict(r=55),
    )
    return 'R² of each model', chart, (
        'R² is the share of the differences between countries that a model explains. 1 is perfect, and 0 is as good as '
        'always guessing the average.'
    )

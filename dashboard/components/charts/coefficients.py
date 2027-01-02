"""Bar chart of the winning model's coefficients, positive and negative."""
import plotly.graph_objects as go

from ...config import CORRELATION_COLORS
from ...model import COEFFICIENTS, FEATURE_LABELS
from .base import figure


def _hover(feature, value):
    direction = 'higher' if value > 0 else 'lower'
    change = 'Almost no effect' if abs(value) < 0.01 else f'{abs(value):.2f} points {direction} when this rises by one standard deviation'
    return [FEATURE_LABELS[feature], '', change, False]


def build(selection):
    ramp = CORRELATION_COLORS[selection.theme]
    values = list(COEFFICIENTS.values())
    bars = go.Bar(
        x=values,
        y=[FEATURE_LABELS[feature] for feature in COEFFICIENTS],
        orientation='h',
        width=0.62,
        marker_color=[ramp[-1] if value > 0 else ramp[0] for value in values],
        text=[f'{value:+.2f}'.replace('-0.00', '0.00') for value in values],
        textposition='outside',
        cliponaxis=False,
        customdata=[_hover(feature, value) for feature, value in COEFFICIENTS.items()],
        hoverinfo='none',
    )
    chart = figure(
        [bars],
        xaxis=dict(
            showticklabels=False, showgrid=False, fixedrange=True, range=[min(values) - 0.2, max(values)],
            zeroline=True, zerolinecolor=selection.ring, zerolinewidth=1,
        ),
        yaxis=dict(autorange='reversed', fixedrange=True, automargin=True, showgrid=False, ticklabelstandoff=8),
        barcornerradius=4,
        export_height=400,
        margin=dict(r=45),  # for the longest bar's value
    )
    return 'Coefficients of the winning model', chart, (
        'Points added to the predicted score when a feature rises by one standard deviation and the others stay the '
        'same. GDP, internet use and life expectancy rise together, so their effects are hard to separate. This shows '
        'what goes together with happiness, not what causes it.'
    )

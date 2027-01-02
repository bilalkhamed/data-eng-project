"""The charts. Each chart has its own file, and base.py has what they share.

To add a chart, write a file with a build function and add one entry to CHARTS, or to
MODEL_CHARTS for the model page.
"""
from . import bars, boxes, coefficients, correlations, histogram, model_scores, predictions, scatter
from .base import Chart

CHARTS = [
    Chart('scatter', scatter.build, scatter.controls),
    Chart('bars', bars.build),
    Chart('boxes', boxes.build),
    Chart('histogram', histogram.build, picks_country=False),
    Chart(
        'correlations', correlations.build, picks_country=False, on_hover=('correlations', 'hover'),
        hint='Click a square to open the pair in the scatter plot.',
    ),
]

# These always show the whole model, so the search, the metric menu and the filters do not change them.
MODEL_CHARTS = [
    Chart('model-scores', model_scores.build, picks_country=False),
    Chart('predictions', predictions.build),
    Chart('coefficients', coefficients.build, picks_country=False),
]

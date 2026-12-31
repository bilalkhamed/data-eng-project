"""The charts page. Each chart has its own file, and base.py has what they share.

To add a chart, write a file with a build function and add one entry to CHARTS.
"""
from . import bars, boxes, correlations, histogram, scatter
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

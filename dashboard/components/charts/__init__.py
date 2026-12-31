"""The charts page. Each chart has its own file, and base.py has what they share.

To add a chart, write a file with a build function and add one entry to CHARTS.
"""
from . import bars, boxes, scatter
from .base import Chart

CHARTS = [
    Chart('scatter', scatter.build, scatter.controls),
    Chart('bars', bars.build),
    Chart('boxes', boxes.build),
]

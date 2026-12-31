"""Fits a straight line through two metrics. Knows nothing about Dash or Plotly."""
from dataclasses import dataclass

import numpy as np

MIN_COUNTRIES = 5  # with fewer, a line says more than the data does


@dataclass(frozen=True)
class Trend:
    """The line, from its left end to its right end, and how well it fits.

    For a metric on a log scale the line is fitted to the logarithms, so it is
    straight on the chart. Its error is then a factor: 1.8 means that values are
    typically up to 1.8 times higher or lower than the line.
    """
    x: list
    y: list
    lower: list  # the line minus and plus the typical error
    upper: list
    r_squared: float  # share of the differences in y that the line explains
    error: float
    inside: int  # countries between lower and upper
    rising: bool


def fit(x, y, log_x=False, log_y=False):
    """Least squares. Returns None when there is too little to fit a line to."""
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if log_x:
        x = np.log10(x)
    if log_y:
        y = np.log10(y)
    if len(x) < MIN_COUNTRIES or np.ptp(x) == 0 or np.ptp(y) == 0:
        return None
    slope, intercept = np.polyfit(x, y, 1)
    misses = y - (slope * x + intercept)
    error = np.sqrt((misses ** 2).sum() / (len(x) - 2))  # residual standard error
    ends = np.array([x.min(), x.max()])
    line = slope * ends + intercept

    def original(values, is_log):
        return (10 ** values if is_log else values).tolist()

    return Trend(
        x=original(ends, log_x),
        y=original(line, log_y),
        lower=original(line - error, log_y),
        upper=original(line + error, log_y),
        r_squared=float(1 - (misses ** 2).sum() / ((y - y.mean()) ** 2).sum()),
        error=float(10 ** error if log_y else error),
        inside=int((np.abs(misses) <= error).sum()),
        rising=bool(slope > 0),
    )

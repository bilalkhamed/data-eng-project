"""Turns the values of a metric into positions on the color scale. Knows nothing about Dash."""
from dataclasses import dataclass

import numpy as np

from .data import COUNTRIES

# The scale covers the middle 90% of UN members. Without this, a few extreme places,
# such as Macau for density or tiny islands for population, would push all the others
# into a few similar colors.
LOW, HIGH = 0.05, 0.95


@dataclass(frozen=True)
class Scale:
    low: float
    middle: float
    high: float
    below: bool  # some values are lower than low, and get the same color as low
    above: bool


def scale_of(metric):
    values = COUNTRIES[metric.column]
    members = values[COUNTRIES['un_member']]
    low, high = members.quantile(LOW), members.quantile(HIGH)
    middle = np.sqrt(low * high) if metric.log_scale else (low + high) / 2
    return Scale(low, middle, high, bool(values.min() < low), bool(values.max() > high))


def positions(metric, countries):
    """0 for the lowest color, 1 for the highest and missing for no data."""
    scale = scale_of(metric)
    values = countries[metric.column].clip(scale.low, scale.high)
    low, high = scale.low, scale.high
    if metric.log_scale:
        values, low, high = np.log(values), np.log(low), np.log(high)
    return (values - low) / (high - low)


def value_at(metric, position):
    """The value at a position on the color scale: the opposite of positions()."""
    scale = scale_of(metric)
    if metric.log_scale:
        return float(np.exp(np.log(scale.low) + position * (np.log(scale.high) - np.log(scale.low))))
    return scale.low + position * (scale.high - scale.low)

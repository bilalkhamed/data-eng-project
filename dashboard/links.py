"""Links to what is on screen, such as /?country=jordan&metric=hdi.

compare adds a second country: /?country=iraq&compare=jordan.
view=charts opens the charts: /?view=charts&metric=gini.
"""
from urllib.parse import parse_qs

from .data import COUNTRIES
from .metrics import METRICS
from .search import normalize


def slug(name):
    return normalize(name).replace(' ', '-')


_NAME_BY_SLUG = {slug(name): name for name in COUNTRIES['common_name']}


def _parameter(query_string, name):
    return parse_qs((query_string or '').lstrip('?')).get(name, [''])[0]


def country_from_url(query_string, parameter='country'):
    """'?country=jordan' -> 'Jordan', or None when there is no such country."""
    return _NAME_BY_SLUG.get(slug(_parameter(query_string, parameter)))


def metric_from_url(query_string):
    """'?metric=hdi' -> 'hdi', or None when there is no such metric."""
    column = _parameter(query_string, 'metric')
    return column if column in METRICS else None


def shows_charts(query_string):
    return _parameter(query_string, 'view') == 'charts'

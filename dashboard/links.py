"""Links to what is on screen, such as /?country=jordan&metric=hdi.

compare adds a second country: /?country=iraq&compare=jordan.
view opens another page: /?view=charts&metric=gini or /?view=model.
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


def view_from_url(query_string):
    """'?view=charts' -> 'charts', or None for the map."""
    view = _parameter(query_string, 'view')
    return view if view in ('charts', 'model') else None

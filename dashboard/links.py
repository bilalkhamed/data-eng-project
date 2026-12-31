"""Links to a single country, such as /?country=jordan, or to two: /?country=iraq&compare=jordan."""
from urllib.parse import parse_qs

from .data import COUNTRIES
from .search import normalize


def slug(name):
    return normalize(name).replace(' ', '-')


_NAME_BY_SLUG = {slug(name): name for name in COUNTRIES['common_name']}


def country_from_url(query_string, parameter='country'):
    """'?country=jordan' -> 'Jordan', or None when there is no such country."""
    values = parse_qs((query_string or '').lstrip('?')).get(parameter, [''])
    return _NAME_BY_SLUG.get(slug(values[0]))

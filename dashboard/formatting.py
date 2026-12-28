"""Turns raw column values into text for people. Knows nothing about Dash."""
import ast
import math

import pandas as pd

NO_DATA = 'No data'
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July',
          'August', 'September', 'October', 'November', 'December']


def is_missing(value):
    return value is None or value is pd.NA or value == '' or (isinstance(value, float) and math.isnan(value))


def parse(value):
    """Lists and dictionaries are saved in the CSV as Python text."""
    return None if is_missing(value) else ast.literal_eval(value)


def split(value):
    """Lists such as borders are saved as "IRQ;ISR;PSE"."""
    return [] if is_missing(value) else value.split(';')


def number(value, decimals=0, prefix='', suffix=''):
    return NO_DATA if is_missing(value) else f'{prefix}{value:,.{decimals}f}{suffix}'


def short_number(value, prefix=''):
    """1234567 -> 1.2 million"""
    if is_missing(value):
        return NO_DATA
    for size, name in [(1e12, 'trillion'), (1e9, 'billion'), (1e6, 'million')]:
        if value >= size:
            return f'{prefix}{value / size:.1f} {name}'
    return f'{prefix}{value:,.0f}'


def year(value):
    return '' if is_missing(value) else str(int(value))


def yes_no(value):
    return 'Yes' if value else 'No'


def words(value):
    """overseas_territory -> Overseas territory"""
    return NO_DATA if is_missing(value) else str(value).replace('_', ' ').capitalize()


def day_and_month(value):
    return f"{value['day']} {MONTHS[value['month'] - 1]}"


def ordinal(n):
    ending = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f'{n}{ending}'


def coordinates(lat, lon):
    if is_missing(lat) or is_missing(lon):
        return NO_DATA
    return f"{abs(lat):.1f}° {'N' if lat >= 0 else 'S'}, {abs(lon):.1f}° {'E' if lon >= 0 else 'W'}"

"""Every number the dashboard shows: its name, format, year and explanation.

The side panel and the comparison read this list, and the map colors and charts
can too. To add a metric, add one entry here.
"""
from dataclasses import dataclass
from functools import partial
from typing import Callable

from .data import OLDEST_CURRENT_YEAR
from .formatting import number, short_number, year


@dataclass(frozen=True)
class Metric:
    column: str
    label: str
    format: Callable[[float], str]
    explanation: str
    year_column: str | None = None
    log_scale: bool = False  # a few huge values would hide the differences between the rest

    def text(self, country):
        return self.format(country[self.column])

    def year(self, country):
        return year(country[self.year_column]) if self.year_column else ''

    def is_old(self, country):
        """True when the value is more than five years older than the newest data."""
        return bool(self.year_column and country[self.year_column] < OLDEST_CURRENT_YEAR)

    def text_with_year(self, country):
        when = self.year(country)
        return f'{self.text(country)} ({when})' if when else self.text(country)

    def rounded_text(self, value):
        """For the legend, where 112,771,738 would be too exact."""
        return short_number(value) if value >= 1e6 and self.format is number else self.format(value)


_METRICS = [
    Metric('population', 'Population', number,
           'Number of people living there.', log_scale=True),
    Metric('population_density', 'People per km²', partial(number, decimals=1),
           'Population divided by area.', log_scale=True),
    Metric('gdp_ppp', 'GDP (PPP)', partial(short_number, prefix='$'),
           'Value of everything produced in a year. PPP adjusts for local prices, so countries can be '
           'compared fairly. In international dollars at 2021 prices.', 'gdp_ppp_year', log_scale=True),
    Metric('gdp_per_capita_ppp', 'GDP per person (PPP)', partial(number, prefix='$'),
           'Yearly production divided by population. PPP adjusts for local prices, so countries can be '
           'compared fairly. In international dollars at 2021 prices.', 'gdp_per_capita_ppp_year', log_scale=True),
    Metric('hdi', 'Human Development Index', partial(number, decimals=3),
           'Combines health, education and income into one number from 0 to 1. Higher is more developed.', 'hdi_year'),
    Metric('happiness_score', 'Happiness score', partial(number, decimals=2),
           'How people rate their own life in surveys, from 0 (worst possible) to 10 (best possible).',
           'happiness_score_year'),
    Metric('life_expectancy', 'Life expectancy', partial(number, decimals=1, suffix=' years'),
           'How long a newborn would live on average if death rates stayed as they are now.', 'life_expectancy_year'),
    Metric('internet_users_pct', 'Internet users', partial(number, decimals=1, suffix='%'),
           'Share of the population that uses the internet.', 'internet_users_pct_year'),
    Metric('urban_population_pct', 'Urban population', partial(number, decimals=1, suffix='%'),
           'Share of the population that lives in towns and cities. Each country defines "urban" itself.',
           'urban_population_pct_year'),
    Metric('gini', 'Inequality (Gini)', partial(number, decimals=1),
           'How unevenly income is spread, from 0 (everyone has the same) to 100 (one person has everything).',
           'gini_year'),
    Metric('development_index', 'Development index', partial(number, decimals=2),
           'A custom metric combining HDI, life expectancy and internet use, after putting them on the same '
           'scale. 0 is about the world average, and higher is more developed.'),
]
METRICS = {metric.column: metric for metric in _METRICS}

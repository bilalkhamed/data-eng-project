"""Loads the country data once and prepares what the dashboard shows."""
import json

from utilities import load_data

from .config import COUNTRIES_CSV, SHAPES_FILE
from .formatting import parse

# Metrics that the feature engineering notebook compares with the subregion. The
# dashboard compares the same ones with the world.
COMPARED_METRICS = ['hdi', 'happiness_score', 'life_expectancy']


def _latest(by_year):
    """{'2006': 33.9, '2010': 33.7} -> (33.7, 2010)"""
    if not by_year:
        return float('nan'), float('nan')
    last = max(by_year)
    return float(by_year[last]), int(last)


def _load_countries():
    countries = load_data(COUNTRIES_CSV)
    countries['flag_url'] = countries['flag_url_png'].fillna('')
    latest_gini = [_latest(parse(text)) for text in countries['gini_coefficient']]
    countries['gini'], countries['gini_year'] = zip(*latest_gini)
    for metric in COMPARED_METRICS:
        # Positions count from the highest. The z-score and rank for the subregion are
        # engineered features in the CSV. These are the same two, but for the world.
        values, by_subregion = countries[metric], countries.groupby('subregion')[metric]
        countries[f'{metric}_subregion_position'] = by_subregion.rank(ascending=False, method='min')
        countries[f'{metric}_subregion_peers'] = by_subregion.transform('count')
        countries[f'{metric}_world_z'] = (values - values.mean()) / values.std()
        countries[f'{metric}_world_rank'] = values.rank(pct=True)
        countries[f'{metric}_world_position'] = values.rank(ascending=False, method='min')
        countries[f'{metric}_world_peers'] = values.count()
    return countries


def _names_with_shapes():
    shapes = json.loads(SHAPES_FILE.read_text(encoding='utf-8'))
    return {feature['id'] for feature in shapes['features']}


COUNTRIES = _load_countries()

# Countries with a shape are drawn as areas. Those without one, and those too
# small to see on a world map, also get a dot at their coordinates.
DOT_MAX_AREA_KM = 5000
_has_shape = COUNTRIES['common_name'].isin(_names_with_shapes())
AREAS = COUNTRIES[_has_shape]
DOTS = COUNTRIES[~_has_shape | (COUNTRIES['area_km'] < DOT_MAX_AREA_KM)]

# Values are the newest available for each country, and some are from long ago. The
# age counts from the newest data and not from today, so it does not change over time.
NEWEST_YEAR = int(COUNTRIES.filter(regex='_year$').select_dtypes('number').max().max())
MAX_AGE_YEARS = 5
OLDEST_CURRENT_YEAR = NEWEST_YEAR - MAX_AGE_YEARS

NAME_BY_CODE = COUNTRIES.dropna(subset=['alpha_3']).set_index('alpha_3')['common_name'].to_dict()
_BY_NAME = COUNTRIES.set_index('common_name', drop=False)


def get_country(name):
    """The row of one country, by its common name."""
    return _BY_NAME.loc[name]

"""Loads the country data once and prepares what the dashboard shows."""
import json

from utilities import load_data

from .config import COUNTRIES_CSV, SHAPES_FILE

# Metrics that the feature engineering notebook compares with the subregion.
SUBREGION_METRICS = ['hdi', 'happiness_score', 'life_expectancy']


def _load_countries():
    countries = load_data(COUNTRIES_CSV)
    countries['flag_url'] = countries['flag_url_png'].fillna('')
    countries['hdi_text'] = countries['hdi'].map('{:.3f}'.format, na_action='ignore').fillna('No HDI data')
    for metric in SUBREGION_METRICS:
        by_subregion = countries.groupby('subregion')[metric]
        countries[f'{metric}_position'] = by_subregion.rank(ascending=False, method='min')  # 1 is the highest
        countries[f'{metric}_peers'] = by_subregion.transform('count')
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

NAME_BY_CODE = COUNTRIES.dropna(subset=['alpha_3']).set_index('alpha_3')['common_name'].to_dict()
_BY_NAME = COUNTRIES.set_index('common_name', drop=False)


def get_country(name):
    """The row of one country, by its common name."""
    return _BY_NAME.loc[name]

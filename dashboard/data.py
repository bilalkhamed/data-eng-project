"""Loads the country data once and prepares what the dashboard shows."""
import json

from utilities import load_data

from .config import COUNTRIES_CSV, SHAPES_FILE


def _load_countries():
    countries = load_data(COUNTRIES_CSV)
    countries['flag_url'] = countries['flag_url_png'].fillna('')
    countries['hdi_text'] = countries['hdi'].map('{:.3f}'.format, na_action='ignore').fillna('No HDI data')
    return countries


def _names_with_shapes():
    shapes = json.loads(SHAPES_FILE.read_text(encoding='utf-8'))
    return {feature['id'] for feature in shapes['features']}


COUNTRIES = _load_countries()

# Countries with a shape are drawn as areas. The rest, mostly small islands and
# microstates, are drawn as dots at their coordinates.
_has_shape = COUNTRIES['common_name'].isin(_names_with_shapes())
AREAS = COUNTRIES[_has_shape]
DOTS = COUNTRIES[~_has_shape]

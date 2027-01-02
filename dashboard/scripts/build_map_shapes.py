"""Converts the Natural Earth shapes to the GeoJSON file the map uses.

Only needed again if the shapes or country names change.
Run from the repository root: python dashboard/scripts/build_map_shapes.py
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
from shapely import box

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from utilities import load_data  # noqa: E402

SHAPES = ROOT / 'data' / 'raw' / 'naturalearth' / 'ne_50m_admin_0_countries.shp'
OUTPUT = ROOT / 'dashboard' / 'assets' / 'countries.geojson'
# The map cannot draw the South Pole, and the edge of Antarctica there came out as
# diagonal cuts. The map stops at 80 degrees south, so nothing visible is lost.
VISIBLE_WORLD = box(-180, -85, 180, 90)
DECIMALS = 3  # about 100 m, finer than the shapes themselves

# These shapes have no ISO code in the file, so they are matched by name.
NAMES_WITHOUT_CODE = {
    'Kosovo': 'Kosovo',
    'N. Cyprus': 'Northern Cyprus',
    'Somaliland': 'Somaliland',
}
SKIPPED = [
    'Indian Ocean Ter.',  # Christmas and Cocos Islands, which are separate rows in our data
    'Siachen Glacier',  # disputed, and not a row in our data
]


def round_coordinates(value):
    return round(value, DECIMALS) if isinstance(value, float) else [round_coordinates(v) for v in value]


countries = load_data(ROOT / 'data' / 'engineered-data.csv')
name_by_code = countries.dropna(subset=['alpha_3']).set_index('alpha_3')['common_name']

shapes = gpd.read_file(SHAPES)
shapes = shapes[~shapes['NAME'].isin(SKIPPED)]
shapes['country'] = shapes['ISO_A3_EH'].map(name_by_code).fillna(shapes['NAME'].map(NAMES_WITHOUT_CODE))
unmatched = shapes.loc[shapes['country'].isna(), 'NAME'].tolist()
if unmatched:
    raise SystemExit(f'No country in the data for: {unmatched}')

shapes = shapes.dissolve('country')[['geometry']]  # one shape per country
shapes['geometry'] = shapes.intersection(VISIBLE_WORLD)
geojson = json.loads(shapes.to_json())
for feature in geojson['features']:
    feature.pop('bbox', None)
    feature['geometry']['coordinates'] = round_coordinates(feature['geometry']['coordinates'])
OUTPUT.write_text(json.dumps(geojson, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(f'Saved {len(shapes)} shapes to {OUTPUT.relative_to(ROOT)}')

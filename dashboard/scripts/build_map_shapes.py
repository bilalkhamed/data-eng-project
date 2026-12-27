"""Converts the Natural Earth shapes to the GeoJSON file the map uses.

Only needed again if the shapes or country names change.
Run from the repository root: python dashboard/scripts/build_map_shapes.py
"""
import json
import sys
from pathlib import Path

import geopandas as gpd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from utilities import load_data  # noqa: E402

SHAPES = ROOT / 'data' / 'raw' / 'naturalearth' / 'naturalearth_lowres.shp'
OUTPUT = ROOT / 'dashboard' / 'assets' / 'countries.geojson'

# These shapes have no ISO code in the file, so they are matched by name.
NAMES_WITHOUT_CODE = {
    'France': 'France',
    'Norway': 'Norway',
    'Kosovo': 'Kosovo',
    'N. Cyprus': 'Northern Cyprus',
    'Somaliland': 'Somaliland',
}

countries = load_data(ROOT / 'data' / 'engineered-data.csv')
name_by_code = countries.dropna(subset=['alpha_3']).set_index('alpha_3')['common_name']

shapes = gpd.read_file(SHAPES)
shapes['country'] = shapes['iso_a3'].map(name_by_code).fillna(shapes['name'].map(NAMES_WITHOUT_CODE))
unmatched = shapes.loc[shapes['country'].isna(), 'name'].tolist()
if unmatched:
    raise SystemExit(f'No country in the data for: {unmatched}')

geojson = json.loads(shapes.set_index('country')[['geometry']].to_json(drop_id=False))
OUTPUT.write_text(json.dumps(geojson, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
print(f'Saved {len(shapes)} shapes to {OUTPUT.relative_to(ROOT)}')

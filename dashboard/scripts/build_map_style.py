"""Writes the map's background style: latitude and longitude lines, no fill.

The sea is the page color behind the map, so it follows the theme.
Run from the repository root: python dashboard/scripts/build_map_style.py
"""
import json
from pathlib import Path

OUTPUT = Path(__file__).resolve().parents[1] / 'assets' / 'map-style.json'
STEP = 15  # degrees between lines
MAX_LATITUDE = 85  # the edge of the map projection

meridians = [[[lon, -MAX_LATITUDE], [lon, MAX_LATITUDE]] for lon in range(-180, 181, STEP)]
parallels = [[[-180, lat], [180, lat]] for lat in range(-75, 76, STEP)]
lines = {
    'type': 'Feature',
    'properties': {},
    'geometry': {'type': 'MultiLineString', 'coordinates': meridians + parallels},
}
style = {
    'version': 8,
    'sources': {'graticule': {'type': 'geojson', 'data': lines}},
    'layers': [
        {
            'id': 'graticule',
            'type': 'line',
            'source': 'graticule',
            'paint': {'line-color': '#b8892b', 'line-opacity': 0.3, 'line-width': 0.7},
        }
    ],
}
OUTPUT.write_text(json.dumps(style, separators=(',', ':')) + '\n', encoding='utf-8')

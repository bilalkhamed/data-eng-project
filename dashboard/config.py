"""Paths, text and map colors used across the dashboard."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTRIES_CSV = ROOT / 'data' / 'engineered-data.csv'
SHAPES_FILE = Path(__file__).parent / 'assets' / 'countries.geojson'

APP_TITLE = 'Countries of the World'

FONTS_URL = (
    'https://fonts.googleapis.com/css2'
    '?family=Crimson+Text:wght@400;600;700&family=Montserrat:wght@400;500;600&display=swap'
)

# Colors Plotly draws inside the map. Page colors, including the sea, are in
# assets/theme.css. The latitude and longitude lines are in assets/map-style.json.
MAP_COLORS = {
    'light': {'land': '#c6c2b8', 'highlight': '#1b5e3f', 'border': '#faf5e9'},
    'dark': {'land': '#56635c', 'highlight': '#7fbf95', 'border': '#0e241b'},
}

# Heatmap colors from the lowest value to the highest, and for countries without
# data. The highest values stand out most from the sea, so dark mode runs from
# dark to light.
HEAT_COLORS = {
    'light': ['#d3e8b4', '#9fcd8c', '#62ad74', '#2b855a', '#0f5c42', '#063528'],
    'dark': ['#1d5a48', '#2c7d5b', '#4fa06b', '#84c17d', '#bddf97', '#f0f7c4'],
}
NO_DATA_COLORS = {'light': '#c9c3ba', 'dark': '#4a5250'}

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

"""Paths, text and map colors used across the dashboard."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTRIES_CSV = ROOT / 'data' / 'engineered-data.csv'
SHAPES_FILE = Path(__file__).parent / 'assets' / 'countries.geojson'

APP_TITLE = 'Countries of the World'

# Colors Plotly draws inside the map. Page colors, including the sea, are in
# assets/style.css. The greens are the ones used in report.pdf.
MAP_COLORS = {
    'light': {'land': '#c3cac6', 'highlight': '#2e8b57', 'border': '#ffffff'},
    'dark': {'land': '#4d5a53', 'highlight': '#7fbf95', 'border': '#12201a'},
}

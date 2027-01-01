"""Paths, text and map colors used across the dashboard."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COUNTRIES_CSV = ROOT / 'data' / 'engineered-data.csv'
MODEL_FILE = ROOT / 'data' / 'happiness-model.json'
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

# One color per region in the charts. Every pair stays distinct for colorblind
# readers, in both themes. The Antarctic has almost no data, so it is gray.
REGION_COLORS = {
    'light': {'Africa': '#bb761b', 'Americas': '#4484e4', 'Asia': '#8b2d23', 'Europe': '#169875',
              'Oceania': '#7a279b', 'Antarctic': '#8b8678'},
    'dark': {'Africa': '#bb961b', 'Americas': '#55a3e7', 'Asia': '#cc4d33', 'Europe': '#238b6f',
             'Oceania': '#b746b9', 'Antarctic': '#8d9993'},
}
# Ring around the countries that were searched for or selected.
RING_COLORS = {'light': '#1f2a24', 'dark': '#f0cf7a'}

# Correlations from -1 to 1. Brown and blue stay distinct for colorblind readers,
# and no correlation is close to the color of the card.
CORRELATION_COLORS = {
    'light': ['#8a5a14', '#d3a557', '#efe8da', '#7dadd2', '#1f5682'],
    'dark': ['#e6b65e', '#8c6b30', '#28423a', '#40729a', '#8fc6ef'],
}

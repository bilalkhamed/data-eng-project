"""Interactions, one file per feature."""
from . import clear_search, country_panel, hover, map_colors, map_view, suggestions, theme


def register_callbacks(app):
    for feature in (theme, map_colors, map_view, clear_search, suggestions, country_panel, hover):
        feature.register(app)

"""Interactions, one file per feature."""
from . import clear_search, hover, map_colors, map_view, theme


def register_callbacks(app):
    for feature in (theme, map_colors, map_view, clear_search, hover):
        feature.register(app)

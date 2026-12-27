"""Interactions, one file per feature."""
from . import clear_search, hover, map_colors, theme


def register_callbacks(app):
    for feature in (theme, map_colors, clear_search, hover):
        feature.register(app)

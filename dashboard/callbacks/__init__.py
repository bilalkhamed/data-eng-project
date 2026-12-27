"""Interactions, one file per feature."""
from . import hover, map_colors, theme


def register_callbacks(app):
    for feature in (theme, map_colors, hover):
        feature.register(app)

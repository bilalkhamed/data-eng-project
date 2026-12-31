"""Interactions, one file per feature."""
from . import charts, clear_search, country_panel, filters, heatmap, hover, map_colors, map_view, suggestions, theme


def register_callbacks(app):
    for feature in (theme, map_colors, map_view, clear_search, suggestions, heatmap, filters, country_panel, hover, charts):
        feature.register(app)

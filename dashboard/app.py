"""Starts the dashboard. Run from the repository root: python -m dashboard.app"""
import dash_bootstrap_components as dbc
from dash import Dash

from .callbacks import register_callbacks
from .config import APP_TITLE, FONTS_URL
from .layout import page_layout


def create_app():
    app = Dash(__name__, title=APP_TITLE, update_title=None, external_stylesheets=[dbc.themes.BOOTSTRAP, FONTS_URL])
    app.layout = page_layout
    register_callbacks(app)
    return app


if __name__ == '__main__':
    create_app().run()

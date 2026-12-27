"""Top bar: app title and the dark mode toggle."""
from dash import html

from ..config import APP_TITLE
from .theme_toggle import theme_toggle


def header():
    return html.Header([html.H1(APP_TITLE, className='header-title'), theme_toggle()], className='header')

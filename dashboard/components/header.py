"""Title, search box and dark mode toggle, floating over the top of the map."""
from dash import html

from ..config import APP_TITLE
from .search_bar import search_bar
from .theme_toggle import theme_toggle


def header():
    return html.Header(
        [html.H1(APP_TITLE, className='header-title'), search_bar(), theme_toggle()],
        className='header',
    )

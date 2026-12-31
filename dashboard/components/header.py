"""Title, map and charts switch, search box, metric menu, filters and dark mode toggle, floating over the top of the map."""
from dash import html

from ..config import APP_TITLE
from .filter_card import filters
from .metric_picker import metric_picker
from .search_bar import search_bar
from .theme_toggle import theme_toggle
from .view_switch import view_switch


def header():
    return html.Header(
        [
            html.H1(APP_TITLE, className='header-title'),
            view_switch(),
            search_bar(),
            html.Div([metric_picker(), filters()], className='map-tools'),
            theme_toggle(),
        ],
        className='header',
    )

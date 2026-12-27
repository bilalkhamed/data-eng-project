"""Puts the page together from its components."""
import dash_bootstrap_components as dbc
from dash import html

from .components.header import header
from .components.search_bar import search_bar
from .components.tooltip import country_tooltip
from .components.world_map import world_map


def page_layout():
    return html.Div(
        [
            header(),
            dbc.Container([search_bar(), world_map()], fluid=True, class_name='page-body'),
            country_tooltip(),
        ],
        className='page',
    )

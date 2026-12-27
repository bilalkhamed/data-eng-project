"""Puts the page together from its components."""
from dash import dcc, html

from .components.header import header
from .components.map_controls import map_controls
from .components.tooltip import country_tooltip
from .components.world_map import world_map


def page_layout():
    return html.Div(
        [
            world_map(),
            header(),
            map_controls(),
            country_tooltip(),
            dcc.Store(id='single-match'),  # the country to fly to, when a search finds only one
        ],
        className='page',
    )

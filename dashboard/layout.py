"""Puts the page together from its components."""
from dash import dcc, html

from .components.country_panel import country_panel
from .components.header import header
from .components.map_controls import map_controls
from .components.tooltip import country_tooltip
from .components.world_map import world_map


def page_layout():
    return html.Div(
        [
            dcc.Location(id='url', refresh=False),
            dcc.Store(id='single-match'),  # name of the country, when a search finds only one
            dcc.Store(id='selected-country'),  # the country shown in the side panel
            world_map(),
            header(),
            map_controls(),
            country_panel(),
            country_tooltip(),
        ],
        className='page',
    )

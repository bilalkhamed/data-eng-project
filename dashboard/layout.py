"""Puts the page together from its components."""
from dash import dcc, html

from .components.charts_page import charts_page
from .components.country_panel import country_panel
from .components.header import header
from .components.legend import legend
from .components.map_controls import map_controls
from .components.model_page import model_page
from .components.shortcuts import shortcuts_help
from .components.tooltip import country_tooltip
from .components.world_map import world_map


def page_layout():
    return html.Div(
        [
            dcc.Location(id='url', refresh=False),
            dcc.Store(id='single-match'),  # name of the country, when a search finds only one
            dcc.Store(id='selected-country'),  # the country shown in the side panel
            dcc.Store(id='compare-with'),  # the first country of a comparison
            dcc.Store(id='picked-suggestion'),  # the country picked in the list under the search box
            dcc.Store(id='filtered-countries'),  # names that match the filters, or None without filters
            world_map(),
            charts_page(),
            model_page(),
            header(),
            map_controls(),
            legend(),
            country_panel(),
            country_tooltip(),
            shortcuts_help(),
        ],
        className='page',
    )

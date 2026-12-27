"""Search box with a match count and a clear button. assets/search.css styles it."""
import dash_bootstrap_components as dbc
from dash import html


def search_bar():
    return html.Div(
        [
            html.Label('Search for a country', htmlFor='country-search', className='visually-hidden'),
            dbc.Input(
                id='country-search',
                type='search',
                placeholder='Search for a country',
                debounce=False,  # update the map on every keystroke
                autocomplete='off',
                class_name='search-input',
            ),
            html.Div(id='search-status', className='search-status', role='status'),
            html.Button('×', id='search-clear', className='search-clear', type='button', **{'aria-label': 'Clear search'}),
        ],
        className='search-bar',
    )

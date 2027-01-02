"""Search box with a match count, a clear button and suggestions. assets/search.css styles it."""
import dash_bootstrap_components as dbc
from dash import html

from ..links import slug
from .shortcuts import modifier_key


def suggestion(country):
    """One line in the list under the search box. assets/suggestions.js handles picking it."""
    name, flag = country['common_name'], country['flag_url']
    return html.Div(
        [
            html.Img(src=flag, alt='', className='suggestion-flag') if flag else html.Span(className='suggestion-flag'),
            html.Span(name, className='suggestion-name'),
            html.Span(country['subregion'], className='suggestion-region'),
        ],
        id=f'suggestion-{slug(name)}',
        role='option',
        className='suggestion',
        **{'data-name': name},
    )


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
            html.Span([html.Kbd(modifier_key()), html.Kbd('K')], className='search-hint', **{'aria-hidden': 'true'}),
            html.Div(id='search-status', className='search-status', role='status'),
            html.Button('×', id='search-clear', className='search-clear', type='button', **{'aria-label': 'Clear search'}),
            html.Div(id='suggestions', className='suggestions', role='listbox', **{'aria-label': 'Matching countries'}),
        ],
        className='search-bar',
    )

"""Top of the panel: flag, names and four key numbers. Always visible."""
from dash import html

from ...formatting import NO_DATA, number, short_number
from ...metrics import METRICS
from ..old_data import year_with_badge
from .parts import term


def _key_number(label, value, when=''):
    return html.Div(
        [
            html.Div(value, className='key-value is-missing' if value == NO_DATA else 'key-value'),
            html.Div(term(label), className='key-label'),
            html.Div(when, className='key-year'),
        ],
        className='key-number',
    )


def panel_header(country):
    flag = country['flag_url']
    names = [
        html.H2(country['common_name'], className='panel-title'),
        html.Div(country['official_name'], className='panel-official-name'),
        html.Div(f"{country['subregion']}, {country['region']}", className='panel-region'),
    ]
    numbers = [
        _key_number('Population', short_number(country['population'])),
        _key_number('GDP per person', number(country['gdp_per_capita_ppp'], prefix='$'), year_with_badge(METRICS['gdp_per_capita_ppp'], country)),
        _key_number('HDI', number(country['hdi'], 3), year_with_badge(METRICS['hdi'], country)),
        _key_number('Happiness', number(country['happiness_score'], 1), year_with_badge(METRICS['happiness_score'], country)),
    ]
    return html.Div(
        [
            html.Div(
                [html.Img(src=flag, alt=f"Flag of {country['common_name']}", className='panel-flag') if flag else None, html.Div(names)],
                className='panel-identity',
            ),
            html.Div(numbers, className='key-numbers'),
        ],
        key=country['common_name'],  # a new key replays the fade when the country changes
        className='panel-fade',
    )

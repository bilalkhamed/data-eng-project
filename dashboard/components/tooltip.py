"""Card that follows the mouse over the map. assets/tooltip.js fills and moves it."""
from dash import html


def country_tooltip():
    return html.Div(
        [
            html.Img(id='tooltip-flag', className='tooltip-flag', alt=''),
            html.Div(
                [
                    html.Div(id='tooltip-name', className='tooltip-name'),
                    html.Div(id='tooltip-detail', className='tooltip-detail'),
                    html.Div('Old Data', id='tooltip-old', className='old-data', hidden=True),
                ]
            ),
        ],
        id='country-tooltip',
        className='country-tooltip',
        hidden=True,
    )

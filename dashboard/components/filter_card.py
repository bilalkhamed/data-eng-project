"""Filters button and the card it opens. assets/filters.js opens, closes and moves it."""
import dash_bootstrap_components as dbc
from dash import dcc, html

from ..data import COUNTRIES
from ..filters import FULL_RANGE, LANGUAGES, subregions_of
from ..groups import GROUPS


def _chips(component_id, options):
    """Choices that look like small buttons. Several can be on."""
    return dbc.Checklist(
        id=component_id, options=options, value=[], inline=True, class_name='filter-chips',
        input_class_name='btn-check', label_class_name='filter-chip',
    )


def _dropdown(component_id, options, placeholder):
    return dcc.Dropdown(id=component_id, options=options, value=[], multi=True, placeholder=placeholder, className='filter-dropdown')


def _icon_button(component_id, icon, label):
    return html.Button(
        html.Span(className=f'control-icon {icon}'), id=component_id, title=label, type='button',
        className='filter-icon', **{'aria-label': label},
    )


def _top():
    return html.Div(
        [
            html.Span('Filters', className='filter-heading'),
            _icon_button('filter-move', 'icon-move', 'Move the filters: drag, or use the arrow keys'),
            _icon_button('filter-close', 'icon-close', 'Close the filters'),
        ],
        id='filter-top',
        className='filter-top',
    )


def _field(title, *children, hint=None):
    return html.Div(
        [html.Div([title, html.Span(hint, className='filter-hint') if hint else None], className='filter-title'), *children],
        className='filter-field',
    )


def filters():
    regions = sorted(COUNTRIES['region'].unique())
    return html.Div(
        [
            html.Button(
                ['Filters', html.Span(id='filter-count', className='filter-count')],
                id='filter-button', type='button', className='filter-button',
                **{'aria-expanded': 'false', 'aria-controls': 'filter-card'},
            ),
            html.Div(
                [
                    _top(),
                    _field('Region', _chips('filter-region', regions)),
                    _field('Subregion', _dropdown('filter-subregion', subregions_of([]), 'Any subregion')),
                    _field('Official languages', _dropdown('filter-language', LANGUAGES, 'Any language'), hint='any of these'),
                    _field('Groups', _chips('filter-group', [{'label': name, 'value': column} for column, name in GROUPS.items()]), hint='in any of these'),
                    html.Div(
                        [
                            html.Div(id='filter-range-title', className='filter-title'),
                            dcc.RangeSlider(
                                *FULL_RANGE, step=1, value=FULL_RANGE, marks=None, id='filter-range',
                                allow_direct_input=False, className='filter-slider',
                            ),
                            html.Div(id='filter-range-text', className='filter-range-text'),
                        ],
                        id='filter-range-field',
                        className='filter-field',
                        hidden=True,
                    ),
                    html.Div('To filter by a value, choose a metric in the menu next to Filters.', id='filter-range-hint', className='filter-hint'),
                    html.Div(id='filter-summary', hidden=True),  # for downloaded charts
                    html.Div(
                        [
                            html.Span(id='filter-status', className='filter-status', role='status'),
                            html.Button('Clear filters', id='filter-clear', type='button', className='filter-clear'),
                        ],
                        className='filter-footer',
                    ),
                ],
                id='filter-card',
                className='filter-card',
                role='group',
                **{'aria-label': 'Filters'},
            ),
        ],
        className='filters',
    )

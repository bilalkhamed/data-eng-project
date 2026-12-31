"""The frame of the panel: close button, header and tabs. It is filled by callbacks."""
import dash_bootstrap_components as dbc
from dash import html

from . import geography, more, overview, society
from .header import panel_header

# (tab id, label, function that builds the tab for a country)
TABS = [
    ('overview', 'Overview', overview.build),
    ('geography', 'Geography', geography.build),
    ('society', 'Society', society.build),
    ('more', 'More', more.build),
]


def country_panel():
    return html.Aside(
        [
            html.Button('×', id='panel-close', className='panel-close', type='button', **{'aria-label': 'Close'}),
            html.Div(id='panel-header'),
            html.Div(id='compare-view', className='compare-view'),
            html.Div(
                [
                    html.Span('Now pick another country on the map or in the search box.', className='compare-hint', role='status'),
                    html.Button('Compare with another country', id='compare-toggle', type='button', className='compare-toggle'),
                ],
                className='compare-actions',
            ),
            # The tabs stay in place when the country changes, so the open tab stays open.
            dbc.Tabs(
                [dbc.Tab(html.Div(id=f'tab-{tab_id}'), label=label, tab_id=tab_id) for tab_id, label, _ in TABS],
                id='panel-tabs',
                active_tab='overview',
                class_name='panel-tabs',
            ),
        ],
        id='country-panel',
        className='country-panel',
        **{'aria-label': 'Country details'},
    )

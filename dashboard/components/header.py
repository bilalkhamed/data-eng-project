"""Top bar: app title and the dark mode toggle."""
import dash_bootstrap_components as dbc
from dash import html

from ..config import APP_TITLE


def header():
    return html.Header(
        [
            html.H1(APP_TITLE, className='header-title'),
            dbc.Switch(
                id='dark-mode',
                label='Dark mode',
                value=False,
                persistence=True,  # the browser remembers the choice
                persistence_type='local',
                class_name='header-toggle',
            ),
        ],
        className='header',
    )

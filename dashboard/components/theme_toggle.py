"""Round sun or moon button for dark mode. assets/toggle.css draws it."""
import dash_bootstrap_components as dbc
from dash import html


def theme_toggle():
    icons = html.Span(
        [
            html.Span(className='toggle-icon icon-sun'),
            html.Span(className='toggle-icon icon-moon'),
            html.Span('Dark mode', className='visually-hidden'),
        ],
        className='toggle-face',
    )
    return dbc.Switch(
        id='dark-mode',
        label=icons,
        value=False,
        persistence=True,  # the browser remembers the choice
        persistence_type='local',
        class_name='theme-toggle',
    )

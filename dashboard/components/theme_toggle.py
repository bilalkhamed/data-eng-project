"""Animated sun and moon switch for dark mode. assets/toggle.css draws it."""
import dash_bootstrap_components as dbc
from dash import html


def theme_toggle():
    picture = html.Span(
        [
            html.Span(className='toggle-stars'),
            html.Span(className='toggle-cloud'),
            html.Span(className='toggle-orb'),
            html.Span('Dark mode', className='visually-hidden'),
        ],
        className='toggle-track',
    )
    return dbc.Switch(
        id='dark-mode',
        label=picture,
        value=False,
        persistence=True,  # the browser remembers the choice
        persistence_type='local',
        class_name='theme-toggle',
    )

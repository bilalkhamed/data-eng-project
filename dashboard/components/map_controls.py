"""Zoom in, zoom out and reset buttons in the corner of the map."""
from dash import html

# (button id, screen reader name, icon class in assets/controls.css)
BUTTONS = [
    ('zoom-in', 'Zoom in', 'icon-plus'),
    ('zoom-out', 'Zoom out', 'icon-minus'),
    ('zoom-reset', 'Show the whole world', 'icon-globe'),
]


def map_controls():
    return html.Div(
        [
            html.Button(
                html.Span(className=f'control-icon {icon}'),
                id=button_id,
                title=label,
                type='button',
                className='control-button',
                **{'aria-label': label},
            )
            for button_id, label, icon in BUTTONS
        ],
        className='map-controls',
    )

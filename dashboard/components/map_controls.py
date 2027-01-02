"""Zoom, reset, download and help buttons in the corner of the map."""
from dash import html

# (button id, screen reader name, icon class in assets/controls.css)
BUTTONS = [
    ('zoom-in', 'Zoom in', 'icon-plus'),
    ('zoom-out', 'Zoom out', 'icon-minus'),
    ('zoom-reset', 'Show the whole world', 'icon-globe'),
]


def map_controls():
    download = 'Download the map as an image'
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
        ] + [
            html.Button(  # assets/export_map.js makes the image
                html.Span(className='control-icon icon-download'), title=download, type='button', className='control-button',
                **{'aria-label': download, 'data-export': 'map'},
            ),
            html.Button(  # assets/shortcuts.js opens the help
                '?', id='shortcuts-open', title='Keyboard shortcuts', type='button', className='control-button control-help',
                **{'aria-label': 'Keyboard shortcuts', 'aria-haspopup': 'dialog'},
            ),
        ],
        className='map-controls',
    )

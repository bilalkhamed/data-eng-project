"""Help menu with the keyboard shortcuts. assets/shortcuts.js opens it and handles the keys."""
from dash import html
from flask import has_request_context, request


def _modifier_key():
    """Cmd on Apple computers and Ctrl on the others. The browser says which one it runs on."""
    browser = request.headers.get('User-Agent', '') if has_request_context() else ''
    return 'Cmd' if 'Mac' in browser else 'Ctrl'


def _rows(modifier):
    """What each shortcut does, and its keys. A list inside is pressed together."""
    return [
        ('Search for a country', [[modifier, 'K'], ['/']]),
        ('Open or close the filters', [['F']]),
        ('Go to the map', [['1']]),
        ('Go to the charts', [['2']]),
        ('Go to the happiness model', [['3']]),
        ('Clear the search, filters and metric', [['R']]),
        ('Close what is open, or show the whole world', [['Esc']]),
        ('Show or hide this menu', [['?']]),
    ]


def _keys(choices):
    parts = []
    for i, together in enumerate(choices):
        parts += [html.Span('or', className='shortcut-or')] if i else []
        parts += [html.Kbd(key) for key in together]
    return parts


def shortcuts_help():
    modifier = _modifier_key()
    return html.Dialog(
        html.Div(
            [
                html.Div(
                    [
                        html.H2('Keyboard shortcuts', id='shortcuts-title', className='shortcuts-title'),
                        html.Button(
                            html.Span(className='control-icon icon-close'), id='shortcuts-close', type='button',
                            className='filter-icon', **{'aria-label': 'Close the shortcuts'},
                        ),
                    ],
                    className='shortcuts-top',
                ),
                html.Dl([
                    html.Div([html.Dt(text), html.Dd(_keys(choices))], className='shortcut')
                    for text, choices in _rows(modifier)
                ]),
            ],
            className='shortcuts-content',
        ),
        id='shortcuts',
        className='shortcuts',
        **{'aria-labelledby': 'shortcuts-title', 'data-modifier': modifier},
    )

"""Dark mode toggle: switches the page theme in the browser."""
from dash import ClientsideFunction, Input


def register(app):
    app.clientside_callback(
        ClientsideFunction(namespace='theme', function_name='apply'),
        Input('dark-mode', 'value'),
    )

"""Shows the country card and highlights the country under the mouse."""
from dash import ClientsideFunction, Input


def register(app):
    app.clientside_callback(
        ClientsideFunction(namespace='hover', function_name='show'),
        Input('world-map', 'hoverData'),
    )

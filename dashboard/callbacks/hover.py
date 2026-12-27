"""Shows the country card while the mouse is over a country."""
from dash import ClientsideFunction, Input


def register(app):
    app.clientside_callback(
        ClientsideFunction(namespace='tooltip', function_name='show'),
        Input('world-map', 'hoverData'),
    )

"""Zoom and reset buttons."""
from dash import ClientsideFunction, Input


def register(app):
    app.clientside_callback(
        ClientsideFunction(namespace='mapView', function_name='buttons'),
        Input('zoom-in', 'n_clicks'),
        Input('zoom-out', 'n_clicks'),
        Input('zoom-reset', 'n_clicks'),
        prevent_initial_call=True,
    )

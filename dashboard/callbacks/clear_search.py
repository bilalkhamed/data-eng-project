"""Clear button in the search box."""
from dash import ClientsideFunction, Input, Output


def register(app):
    app.clientside_callback(
        ClientsideFunction(namespace='search', function_name='clear'),
        Output('country-search', 'value'),
        Input('search-clear', 'n_clicks'),
        prevent_initial_call=True,
    )

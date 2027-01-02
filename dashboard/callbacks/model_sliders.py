"""Connects the sliders on the model page to assets/model_sliders.js."""
from dash import ClientsideFunction, Input, Output, State

from ..components.model_sliders import SLIDERS, slider_id


def register(app):
    sliders = [slider_id(feature) for feature in SLIDERS]

    app.clientside_callback(
        ClientsideFunction(namespace='modelSliders', function_name='start'),
        *[Output(slider, 'value') for slider in sliders],
        Input('slider-start', 'value'),
        Input('slider-reset', 'n_clicks'),
        State('slider-model', 'data'),
        prevent_initial_call=True,
    )

    app.clientside_callback(
        ClientsideFunction(namespace='modelSliders', function_name='predict'),
        Output('slider-score', 'children'),
        Output('slider-score-bar', 'style'),
        Output('slider-change', 'children'),
        Output('slider-actual', 'children'),
        *[Output(f'{slider}-text', 'children') for slider in sliders],
        Input('slider-model', 'data'),
        Input('slider-start', 'value'),
        *[Input(slider, 'value') for slider in sliders],
    )

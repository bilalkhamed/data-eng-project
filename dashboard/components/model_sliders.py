"""Sliders that change the features of a country and show what the model would predict.

assets/model_sliders.js calculates the score in the browser, so it follows the slider.
"""
import dash_bootstrap_components as dbc
import numpy as np
from dash import dcc, html

from ..data import COUNTRIES
from ..model import COEFFICIENTS, INTERCEPT, PREDICTED, SCALE

TYPICAL = 'typical'  # starts with the middle value of every feature
# Feature: label and step. GDP and density are logarithms, like in the model.
SLIDERS = {
    'log_gdp_per_capita': ('GDP per person', 0.01),
    'internet_users_pct': ('Internet users', 0.5),
    'life_expectancy': ('Life expectancy', 0.1),
    'urban_population_pct': ('Urban population', 0.5),
    'log_population_density': ('People per km²', 0.01),
    'num_languages': ('Number of languages', 1),
    'num_borders': ('Number of borders', 1),
}


def slider_id(feature):
    return f"slider-{feature.replace('_', '-')}"


def _starting_points():
    countries = COUNTRIES[COUNTRIES['common_name'].isin(PREDICTED)].sort_values('common_name')
    countries = countries.assign(
        log_gdp_per_capita=np.log10(countries['gdp_per_capita_ppp']),
        log_population_density=np.log10(countries['population_density']),
    )
    points = {
        country['common_name']: {'values': [float(country[feature]) for feature in SLIDERS], 'actual': float(country['happiness_score'])}
        for _, country in countries.iterrows()
    }
    return {TYPICAL: {'values': [SCALE[feature]['median'] for feature in SLIDERS], 'actual': None}, **points}


def _model(starting_points):
    """Everything the browser needs to predict a score, with the features in the order of the sliders."""
    return {
        'intercept': INTERCEPT,
        'features': [
            {'name': feature, 'coefficient': COEFFICIENTS[feature], 'mean': SCALE[feature]['mean'], 'std': SCALE[feature]['std']}
            for feature in SLIDERS
        ],
        'starting_points': starting_points,
    }


def _slider(feature):
    label, step = SLIDERS[feature]
    scale = SCALE[feature]
    return html.Div(
        [
            html.Div([html.Span(label), html.Span(id=f'{slider_id(feature)}-text', className='slider-value')], className='slider-label'),
            dcc.Slider(
                scale['min'], scale['max'], step=step, value=scale['median'], marks=None, updatemode='drag',
                id=slider_id(feature), allow_direct_input=False, className='model-slider',
            ),
        ],
        className='slider-field',
    )


def _result():
    return html.Div(
        [
            html.Div('Predicted happiness', className='result-label'),
            html.Div(id='slider-score', className='result-score', **{'aria-live': 'polite'}),
            html.Div(html.Div(id='slider-score-bar', className='result-fill'), className='result-bar'),
            html.Div([html.Span('0'), html.Span('10')], className='result-ends'),
            html.P(id='slider-change', className='result-text'),
            html.P(id='slider-actual', className='result-text'),
        ],
        className='model-result',
    )


def model_sliders():
    starting_points = _starting_points()
    options = [{'label': 'Typical country', 'value': TYPICAL}, *({'label': name, 'value': name} for name in starting_points if name != TYPICAL)]
    return html.Section(
        [
            dcc.Store(id='slider-model', data=_model(starting_points)),
            html.Div(
                [
                    html.H2('Try it yourself', id='model-sliders-title', className='chart-title'),
                    html.Div(
                        [
                            html.Label('Start from', htmlFor='slider-start', className='chart-menu-label'),
                            dbc.Select(id='slider-start', value=TYPICAL, options=options, class_name='chart-menu'),
                            html.Button('Reset', id='slider-reset', type='button', className='slider-reset'),
                        ],
                        className='chart-menu-field slider-start',
                    ),
                ],
                className='chart-top',
            ),
            html.Div([html.Div([_slider(feature) for feature in SLIDERS], className='slider-fields'), _result()], className='slider-layout'),
            html.P(
                'Move a slider to see what the best model would predict. This shows what goes together with happiness, not '
                'what would happen if a country really changed. Unusual combinations, such as a high GDP with almost no '
                'internet, give unreliable scores. Here the model has learned from all the countries, so its scores '
                'differ slightly from the chart above.',
                className='chart-note',
            ),
        ],
        className='chart-card card-sliders',
        **{'aria-labelledby': 'model-sliders-title'},
    )

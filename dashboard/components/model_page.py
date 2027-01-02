"""The page about the happiness model. assets/model.css styles it, on top of charts.css."""
from dash import html

from ..model import PREDICTED, SCORES, WINNER
from .charts import MODEL_CHARTS
from .charts_page import chart_card, region_legend
from .model_sliders import model_sliders


def _fact(value, meaning):
    return html.Div([html.Dt(value), html.Dd(meaning)], className='model-fact')


def _intro():
    return html.Div(
        [
            html.H2('Can we predict happiness?', className='model-title'),
            html.P(
                f'We tried {len(SCORES)} models that predict how people in {len(PREDICTED)} countries rate their lives, from 0 '
                'to 10. Each country was predicted by a model trained on all the other countries (leave-one-out), so no '
                'model had seen the answer.',
                className='model-text',
            ),
            html.Dl(
                [
                    _fact(f'{WINNER.r2:.0%}', 'of the differences between countries are explained by the best model (R²)'),
                    _fact(f'{WINNER.average_error:.2f} points', 'is how far off its predictions are on average'),
                ],
                className='model-facts',
            ),
        ],
        className='model-intro',
    )


def _score_table():
    """The same look as a chart card."""
    rows = [
        html.Tr(
            [html.Th(score.model, scope='row'), *(html.Td(f'{value:.3f}') for value in (score.r2, score.average_error, score.rmse))],
            className='is-winner' if score.is_winner else None,
        )
        for score in SCORES
    ]
    return html.Section(
        [
            html.H2('Error metrics', id='model-scores-title', className='chart-title'),
            html.Table(
                [html.Thead(html.Tr([html.Th(name, scope='col') for name in ('Model', 'R²', 'Average error', 'RMSE')])), html.Tbody(rows)],
                className='model-table',
            ),
            html.P(
                'Average error and RMSE are in points of happiness, and lower is better. RMSE counts big misses more.',
                className='chart-note',
            ),
        ],
        className='chart-card card-table',
        **{'aria-labelledby': 'model-scores-title'},
    )


def model_page():
    scores, predictions, coefficients = (chart_card(chart) for chart in MODEL_CHARTS)
    return html.Main(
        [
            _intro(),
            html.Div([scores, _score_table()], className='model-grid'),
            region_legend(),
            html.Div([predictions, coefficients], className='model-grid'),
            model_sliders(),
        ],
        id='model-page',
        className='charts-page',
    )

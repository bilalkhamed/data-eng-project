"""The results of the happiness model, made by notebooks/08-happiness-model.ipynb."""
import json
from dataclasses import dataclass

from .config import MODEL_FILE

FEATURE_LABELS = {
    'log_gdp_per_capita': 'GDP per person (log)',
    'life_expectancy': 'Life expectancy',
    'internet_users_pct': 'Internet users',
    'urban_population_pct': 'Urban population',
    'log_population_density': 'People per km² (log)',
    'num_languages': 'Number of languages',
    'num_borders': 'Number of borders',
}


@dataclass(frozen=True)
class Score:
    """How well a model did when it predicted countries that it had not seen."""
    model: str
    r2: float  # share of the differences between countries that the model explains
    average_error: float  # in points of happiness
    rmse: float  # the same, but big misses count more
    is_winner: bool


_results = json.loads(MODEL_FILE.read_text(encoding='utf-8'))

SCORES = [  # from the best model to the worst
    Score(row['model'], row['R²'], row['average error'], row['RMSE'], row['model'] == _results['winner'])
    for row in _results['models']
]
WINNER = next(score for score in SCORES if score.is_winner)
INTERCEPT = _results['intercept']
# Points of happiness per standard deviation of a feature, from the highest to the lowest.
COEFFICIENTS = _results['coefficients']
SCALE = _results['scale']  # min, median, max, mean and std of every feature
PREDICTED = _results['predictions']  # the winner's prediction by country name

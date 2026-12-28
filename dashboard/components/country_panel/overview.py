"""Overview tab: description, indicators and comparison with the subregion."""
from dash import html

from ...formatting import is_missing, number, ordinal, parse, year
from .parts import facts, section

COMPARED = [('hdi', 'HDI'), ('happiness_score', 'Happiness'), ('life_expectancy', 'Life expectancy')]


def _latest_gini(country):
    by_year = parse(country['gini_coefficient'])
    if not by_year:
        return None, ''
    latest = max(by_year)
    return number(by_year[latest], 1), latest


def _indicators(country):
    return facts([
        ('Population', number(country['population'])),
        ('People per km²', number(country['population_density'], 1)),
        ('GDP (PPP)', number(country['gdp_ppp'] / 1e9, 1, prefix='$', suffix=' billion'), year(country['gdp_ppp_year'])),
        ('GDP per person (PPP)', number(country['gdp_per_capita_ppp'], prefix='$'), year(country['gdp_per_capita_ppp_year'])),
        ('Human Development Index', number(country['hdi'], 3), year(country['hdi_year'])),
        ('Happiness score (0 to 10)', number(country['happiness_score'], 2), year(country['happiness_score_year'])),
        ('Life expectancy', number(country['life_expectancy'], 1, suffix=' years'), year(country['life_expectancy_year'])),
        ('Internet users', number(country['internet_users_pct'], 1, suffix='%'), year(country['internet_users_pct_year'])),
        ('Urban population', number(country['urban_population_pct'], 1, suffix='%'), year(country['urban_population_pct_year'])),
        ('Inequality (Gini, 0 to 100)', *_latest_gini(country)),
        ('Development index (0 is average)', number(country['development_index'], 2)),
    ])


def _comparison(country, metric, label):
    """Where the country stands in its subregion, from the engineered z-score and rank."""
    if is_missing(country[metric]):
        return html.Div([html.Div([html.Span(label), html.Span('No data', className='is-missing')], className='compare-top')])
    peers = int(country[f'{metric}_peers'])
    z = country[f'{metric}_subregion_z']
    if is_missing(z):
        detail = 'The only one with data in its subregion'
    elif abs(z) < 0.1:
        detail = 'About average for its subregion'
    else:
        detail = f"{abs(z):.1f} standard deviations {'above' if z > 0 else 'below'} the subregion average"
    share = country[f'{metric}_subregion_rank'] * 100
    return html.Div(
        [
            html.Div(
                [html.Span(label), html.Strong(f"{ordinal(int(country[f'{metric}_position']))} of {peers}")],
                className='compare-top',
            ),
            html.Div(html.Div(style={'width': f'{share:.0f}%'}, className='compare-fill'), className='compare-track'),
            html.Div(detail, className='compare-detail'),
        ],
        className='compare',
    )


def build(country):
    return [
        html.P(country['long_description'], className='panel-description'),
        section('Indicators', _indicators(country)),
        section(f"Compared with {country['subregion']}", *[_comparison(country, *item) for item in COMPARED]),
    ]

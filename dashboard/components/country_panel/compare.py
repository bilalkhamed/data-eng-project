"""Two countries side by side. Takes the place of the tabs while comparing."""
from dash import html

from ...data import COUNTRIES, NAME_BY_CODE
from ...formatting import NO_DATA, is_missing, number, split
from ...groups import GROUPS
from ...metrics import METRICS
from ..old_data import year_with_badge
from .parts import section, term

# Position of each value among all countries, from 0 (lowest) to 1 (highest).
_POSITIONS = COUNTRIES.set_index('common_name')[list(METRICS)].rank(pct=True)


def _column_head(country, side):
    flag = country['flag_url']
    return html.Div(
        [
            html.Img(src=flag, alt='', className='compare-flag') if flag else None,
            html.H2(country['common_name'], className='compare-name'),
            html.Div(country['subregion'], className='panel-region'),
        ],
        className=f'compare-head side-{side}',
    )


def _value(country, metric, side):
    text = metric.text(country)
    if text == NO_DATA:
        return html.Div(NO_DATA, className='compare-cell is-missing')
    width = _POSITIONS.at[country['common_name'], metric.column] * 100
    return html.Div(
        [
            html.Div(text, className='compare-value'),
            html.Div(html.Div(style={'width': f'{width:.0f}%'}, className='compare-bar-fill'), className='compare-track'),
            html.Div(year_with_badge(metric, country), className='key-year'),
        ],
        className=f'compare-cell side-{side}',
    )


def _numbers(first, second):
    cells = []
    for metric in METRICS.values():
        cells += [html.Div(term(metric.label), className='compare-label'), _value(first, metric, 'a'), _value(second, metric, 'b')]
    return html.Div(cells, className='compare-grid')


def _facts(first, second):
    rows = [
        ('Capital', lambda c: ', '.join(split(c['capitals_list']))),
        ('Area', lambda c: number(c['area_km'], 0 if c['area_km'] >= 10 else 2, suffix=' km²')),
        ('Government', lambda c: c['government_type']),
        ('Languages', lambda c: ', '.join(split(c['languages_list']))),
        ('Currency', lambda c: ', '.join(split(c['currency_names']))),
    ]
    cells = []
    for label, get in rows:
        cells.append(html.Div(label, className='compare-label'))
        for country in (first, second):
            value = get(country)
            missing = is_missing(value)
            cells.append(html.Div(NO_DATA if missing else value, className='compare-cell is-missing' if missing else 'compare-cell'))
    return html.Div(cells, className='compare-grid')


def _in_common(first, second):
    groups = [label for column, label in GROUPS.items() if first[column] and second[column]]
    languages = [name for name in split(first['languages_list']) if name in split(second['languages_list'])]
    neighbors = second['common_name'] in [NAME_BY_CODE[code] for code in split(first['borders'])]
    lines = [
        ('Land border', 'Yes' if neighbors else 'No'),
        ('Groups', ', '.join(groups) or 'None'),
        ('Languages', ', '.join(languages) or 'None'),
    ]
    return html.Dl([item for label, text in lines for item in (html.Dt(label), html.Dd(text))], className='facts')


def compare_view(first, second):
    return html.Div(
        [
            html.Div([html.Div(), _column_head(first, 'a'), _column_head(second, 'b')], className='compare-grid compare-heads'),
            html.Div(
                [
                    section(
                        'Indicators',
                        html.P('Each bar shows where the value stands among all countries, from lowest to highest.', className='compare-note'),
                        _numbers(first, second),
                    ),
                    section('Facts', _facts(first, second)),
                    section('In common', _in_common(first, second)),
                ],
                className='compare-scroll',
            ),
        ],
        key=f"{first['common_name']}-{second['common_name']}",  # replays the fade
        className='panel-fade compare-content',
    )

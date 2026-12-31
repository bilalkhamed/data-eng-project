"""Small building blocks shared by the tabs."""
from dash import html

from ...data import get_country
from ...explanations import EXPLANATIONS
from ...formatting import NO_DATA
from ...metrics import METRICS
from ..old_data import year_with_badge


def section(title, *children):
    return html.Section([html.H3(title, className='panel-section-title'), *children], className='panel-section')


def term(label):
    """The label, with its explanation on hover, focus or tap if it has one. See assets/terms.js."""
    if label not in EXPLANATIONS:
        return label
    return html.Button(
        label, type='button', className='term',
        **{'data-explanation': EXPLANATIONS[label], 'aria-label': f'{label}. {EXPLANATIONS[label]}'},
    )


def metric_rows(country):
    return [(metric.label, metric.text(country), year_with_badge(metric, country)) for metric in METRICS.values()]


def facts(rows):
    """Two columns: label and value. A row is (label, value) or (label, value, year)."""
    items = []
    for label, value, *year in rows:
        missing = value == NO_DATA or value is None
        items.append(html.Dt(term(label)))
        items.append(
            html.Dd(
                [NO_DATA if missing else value, html.Span(year[0], className='fact-year') if year and year[0] else None],
                className='is-missing' if missing else '',
            )
        )
    return html.Dl(items, className='facts')


def badges(texts):
    return html.Div([html.Span(text, className='badge-item') for text in texts], className='chips')


def country_link(name, place):
    """Button that opens another country. place keeps ids unique within the panel."""
    flag = get_country(name)['flag_url']
    return html.Button(
        [html.Img(src=flag, alt='', className='chip-flag') if flag else None, name],
        id={'type': 'country-link', 'place': place, 'name': name},
        type='button',
        className='country-link',
    )

"""Grey badge for values that are much older than the rest."""
from dash import html

from ..data import MAX_AGE_YEARS, NEWEST_YEAR

EXPLANATION = (
    f'More than {MAX_AGE_YEARS} years older than the newest data ({NEWEST_YEAR}). '
    'It is the latest value available, but it may no longer be right.'
)


def old_data_badge():
    return html.Span('Old Data', className='old-data', tabIndex=0, **{'data-explanation': EXPLANATION})


def year_with_badge(metric, country):
    """The year of a value, followed by the badge when it is old."""
    year = metric.year(country)
    return [year, old_data_badge()] if metric.is_old(country) else year

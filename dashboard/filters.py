"""Finds the countries that match the filters. Knows nothing about Dash or the map."""
from .data import COUNTRIES
from .formatting import split
from .heat import positions

FULL_RANGE = [0, 100]  # percent of the color scale


LANGUAGES = sorted({language for text in COUNTRIES['languages_list'] for language in split(text)})


def subregions_of(regions):
    """Subregions of the chosen regions, or all of them when none is chosen."""
    chosen = COUNTRIES[COUNTRIES['region'].isin(regions)] if regions else COUNTRIES
    return sorted(chosen['subregion'].unique())


def filter_countries(regions=(), subregions=(), languages=(), groups=(), metric=None, value_range=None):
    """Return the names that match every filter in use, or None when there are none.

    Within one filter, a country has to match any of the choices: choosing EU and
    NATO finds the members of either.
    """
    has_range = metric is not None and value_range is not None and list(value_range) != FULL_RANGE
    if not (regions or subregions or languages or groups or has_range):
        return None
    matches = COUNTRIES['common_name'].notna()
    if regions:
        matches &= COUNTRIES['region'].isin(regions)
    if subregions:
        matches &= COUNTRIES['subregion'].isin(subregions)
    if languages:
        matches &= COUNTRIES['languages_list'].map(lambda text: not set(languages).isdisjoint(split(text)))
    if groups:
        matches &= COUNTRIES[list(groups)].any(axis=1)
    if has_range:
        low, high = value_range
        matches &= (positions(metric, COUNTRIES) * 100).round(6).between(low, high)  # False without data
    return COUNTRIES.loc[matches, 'common_name'].tolist()

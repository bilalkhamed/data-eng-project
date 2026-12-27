"""Finds countries by name. Knows nothing about Dash or the map."""
import unicodedata

from .data import COUNTRIES

# Well-known names that are missing from the data's alternate names.
EXTRA_NAMES = {'Ivory Coast': ["Côte d'Ivoire"]}


def normalize(text):
    """Lowercase, without accents or punctuation, so "sao tome" finds "São Tomé"."""
    decomposed = unicodedata.normalize('NFKD', text.casefold())
    letters = ''.join(c for c in decomposed if not unicodedata.combining(c))
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in letters).split())


def _index_entry(country):
    alternates = country.alternate_names.split(';') if isinstance(country.alternate_names, str) else []
    alternates += EXTRA_NAMES.get(country.common_name, [])
    return normalize(country.common_name), [normalize(name) for name in alternates]


_INDEX = {country.common_name: _index_entry(country) for country in COUNTRIES.itertuples()}


def find_countries(query):
    """Return the set of common names that match what the user typed.

    A match is the start of any word in the common name ("kor" finds both
    Koreas), or the start of an alternate name ("holland" finds Netherlands).
    """
    query = normalize(query or '')
    if not query:
        return set()
    return {
        name
        for name, (common, alternates) in _INDEX.items()
        if f' {query}' in f' {common}' or any(alt.startswith(query) for alt in alternates)
    }

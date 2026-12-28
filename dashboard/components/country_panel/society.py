"""Society tab: government, memberships, languages, currencies and flag."""
from dash import html

from ...data import NAME_BY_CODE
from ...formatting import NO_DATA, is_missing, parse, split, words, yes_no
from .parts import badges, country_link, facts, section

GROUPS = {
    'african_union': 'African Union', 'arab_league': 'Arab League', 'asean': 'ASEAN', 'brics': 'BRICS',
    'commonwealth': 'Commonwealth', 'eu': 'EU', 'eurozone': 'Eurozone', 'g7': 'G7', 'g20': 'G20',
    'nato': 'NATO', 'oecd': 'OECD', 'opec': 'OPEC', 'schengen': 'Schengen Area',
}


def _un_status(country):
    if country['un_member']:
        return 'Member'
    return 'Observer' if country['un_observer'] else 'Not a member'


def _government(country):
    rows = [
        ('Government', NO_DATA if is_missing(country['government_type']) else country['government_type']),
        ('United Nations', _un_status(country)),
        ('Sovereign state', yes_no(country['sovereign'])),
        ('Disputed', yes_no(country['disputed'])),
    ]
    if country['dependency']:
        rows.append(('Dependency type', words(country['dependency_type'])))
    if not is_missing(country['parent_alpha3']):
        label = 'Belongs to' if country['dependency'] else 'Claimed by or linked to'
        rows.append((label, country_link(NAME_BY_CODE[country['parent_alpha3']], 'parent')))
    return facts(rows)


def _languages(country):
    languages = parse(country['languages']) or []
    return facts([(item['name'], f"{item['native_name']} ({item['iso639_3']})") for item in languages])


def _currencies(country):
    currencies = parse(country['currencies']) or []
    return facts([(item['name'], f"{item['symbol']} ({item['code']})" if item['symbol'] else item['code']) for item in currencies])


def _names(country):
    native = parse(country['native_names']) or {}
    # The same name can appear once per language, so keep each one once, in order.
    names = dict.fromkeys(item['official'] for item in native.values())
    return facts([
        ('Native names', ', '.join(names) or None),
        ('Other names', ', '.join(split(country['alternate_names'])) or None),
        ('People', None if is_missing(country['demonym']) else country['demonym']),
    ])


def _flag(country):
    if is_missing(country['flag_description']):
        return html.P('No flag in the data', className='is-missing')
    colors = [color['hex'] for color in parse(country['flag_colors'])['palette'] if color['proportion'] >= 0.02]
    return html.Div([
        html.P(country['flag_description']),
        html.Div([html.Span(style={'background': color}, title=color, className='swatch') for color in colors], className='chips'),
    ])


def build(country):
    groups = [label for column, label in GROUPS.items() if country[column]]
    none = html.P('None', className='is-missing')
    return [
        section('Government', _government(country)),
        section(f'International groups ({len(groups)})', badges(groups) if groups else html.P('None of the 13 we track', className='is-missing')),
        section(f"Languages ({country['num_languages']})", _languages(country) if country['num_languages'] else none),
        section(f"Currencies ({country['num_currencies']})", _currencies(country) if country['num_currencies'] else none),
        section('Names', _names(country)),
        section('Flag', _flag(country)),
    ]

"""More tab: everyday facts, codes, links and translated names."""
from dash import html

from ...formatting import day_and_month, is_missing, parse, words
from .parts import facts, section

CODES = [
    ('ISO alpha-2', 'alpha_2'), ('ISO alpha-3', 'alpha_3'), ('ISO numeric', 'ccn3'), ('ISO status', 'iso_status'),
    ('Olympics (IOC)', 'cioc'), ('FIFA', 'fifa'), ('FIPS', 'fips'), ('GEC', 'gec'),
]
LINKS = [
    ('Official website', 'official_link'), ('Wikipedia', 'wikipedia_link'),
    ('Google Maps', 'google_maps_link'), ('OpenStreetMap', 'open_street_maps_link'),
]


def _everyday(country):
    calling_codes = [f'+{code}' for code in parse(country['calling_codes'])]
    fiscal = parse(country['fiscal_year_start'])
    return facts([
        ('Drives on the', words(country['driving_side'])),
        ('Car sign', None if is_missing(country['car_signs']) else ', '.join(country['car_signs'].split(';'))),
        ('Calling code', ', '.join(calling_codes) or None),
        ('Internet domain', ', '.join(parse(country['tlds']) or []) or None),
        ('Postal code format', parse(country['postal_code'])['format'] or None),
        ('Week starts on', words(country['start_of_week'])),
        ('School year starts', day_and_month(parse(country['academic_year_start']))),
        ('Government fiscal year starts', day_and_month(fiscal['government'])),
        ('Company fiscal year starts', day_and_month(fiscal['corporate'])),
        ('Personal tax year starts', day_and_month(fiscal['personal'])),
        ('Measurements', words(country['measurement_system'])),
        ('Temperature', words(country['temperature_scale'])),
        ('Number format', f"1{country['thousands_separator']}234{country['decimal_separator']}5"),
    ])


def _links(country):
    return html.Div(
        [
            html.A(label, href=country[column], target='_blank', rel='noopener noreferrer', className='outside-link')
            for label, column in LINKS if not is_missing(country[column])
        ],
        className='chips',
    )


def _translations(country):
    names = parse(country['name_translations'])
    return html.Details([
        html.Summary(f'Name in {len(names)} languages'),
        facts([(code, item['common']) for code, item in names.items()]),
    ])


def build(country):
    codes = [(label, words(country[column]) if column == 'iso_status' else None if is_missing(country[column]) else country[column])
             for label, column in CODES]
    return [
        section('Everyday facts', _everyday(country)),
        section('Links', _links(country)),
        section('Codes', facts(codes)),
        section('Translations', _translations(country)),
    ]

"""Geography tab: capital, location, time zones and neighbors."""
from dash import html

from ...data import NAME_BY_CODE
from ...formatting import coordinates, number, parse, split, yes_no
from .parts import badges, country_link, facts, section

CAPITAL_ROLES = ['administrative', 'constitutional', 'executive', 'judicial', 'legislative']


def _capitals(country):
    """'Pretoria (executive), Cape Town (legislative)', or just the name when no role is given."""
    capitals = []
    for capital in parse(country['capitals']) or []:
        roles = [role for role in CAPITAL_ROLES if capital['attributes'].get(role)]
        capitals.append(f"{capital['name']} ({', '.join(roles)})" if roles else capital['name'])
    return ', '.join(capitals) or None


def build(country):
    neighbors = [NAME_BY_CODE[code] for code in split(country['borders'])]
    timezones = split(country['timezones'])
    return [
        section('Location', facts([
            ('Capital', _capitals(country)),
            ('Capital coordinates', coordinates(country['primary_capital_lat'], country['primary_capital_lng'])),
            ('Region', country['region']),
            ('Subregion', country['subregion']),
            ('Continent', ', '.join(parse(country['continents']))),
            ('Coordinates', coordinates(country['lat'], country['long'])),
            ('Area', number(country['area_km'], 0 if country['area_km'] >= 10 else 2, suffix=' km²')),
            ('Landlocked', yes_no(country['landlocked'])),
        ])),
        section(
            f"Land neighbors ({country['num_borders']})",
            html.Div([country_link(name, 'neighbor') for name in neighbors], className='chips')
            if neighbors else html.P('No land borders', className='is-missing'),
        ),
        section(f"Time zones ({country['num_timezones']})", badges(timezones)),
    ]

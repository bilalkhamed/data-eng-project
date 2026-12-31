"""The world map: gray countries with search matches in green, or a heatmap of one metric."""
import plotly.graph_objects as go
from dash import Patch, dcc

from ..config import HEAT_COLORS, MAP_COLORS, NO_DATA_COLORS
from ..data import AREAS, DOTS
from ..heat import positions

# Position of each trace in the figure.
AREA_TRACE, DOT_OUTLINE_TRACE, DOT_TRACE = 0, 1, 2

# On a heatmap, countries without data are 0 and the colors start here.
HEAT_START = 0.1
FADED = 0.2  # opacity of countries that do not match the search on a heatmap


def _highlight_flags(countries, highlighted):
    """1 for highlighted countries, 0 for the rest."""
    return countries['common_name'].isin(highlighted).astype(int).tolist()


def _colorscale(colors):
    return [[0, colors['land']], [1, colors['highlight']]]


def _heat_values(countries, metric):
    return (HEAT_START + (1 - HEAT_START) * positions(metric, countries)).fillna(0).tolist()


def _heat_colorscale(theme):
    ramp = HEAT_COLORS[theme]
    steps = [[HEAT_START + (1 - HEAT_START) * i / (len(ramp) - 1), color] for i, color in enumerate(ramp)]
    edge = HEAT_START / 2  # a sharp change between "no data" and the lowest color
    return [[0, NO_DATA_COLORS[theme]], [edge, NO_DATA_COLORS[theme]], [edge, ramp[0]], *steps]


def _hover_data(countries, metric=None):
    """Name, flag, a line of text and whether it is old data, in the order used by assets/tooltip.js."""
    lines = [metric.text_with_year(row) for _, row in countries.iterrows()] if metric else countries['subregion']
    old = [metric.is_old(row) for _, row in countries.iterrows()] if metric else [False] * len(countries)
    return [list(item) for item in zip(countries['common_name'], countries['flag_url'], lines, old)]


def build_map(theme='light'):
    colors = MAP_COLORS[theme]
    shared = dict(zmin=0, zmax=1, colorscale=_colorscale(colors), showscale=False)
    areas = go.Choroplethmap(
        geojson='/assets/countries.geojson',  # loaded by the browser, so updates stay small
        locations=AREAS['common_name'].tolist(),
        z=_highlight_flags(AREAS, set()),
        customdata=_hover_data(AREAS),
        marker=dict(line=dict(color=colors['border'], width=0.8)),
        hoverinfo='none',  # hides Plotly's own label but keeps hover events
        **shared,
    )
    position = dict(lat=DOTS['lat'].tolist(), lon=DOTS['long'].tolist(), mode='markers')
    dot_outline = go.Scattermap(**position, marker=dict(size=11, color=colors['border']), hoverinfo='skip')
    dots = go.Scattermap(
        **position,
        customdata=_hover_data(DOTS),
        marker=dict(
            size=8,
            color=_highlight_flags(DOTS, set()),
            cmin=0,
            cmax=1,
            colorscale=_colorscale(colors),
            showscale=False,
        ),
        hoverinfo='none',
    )
    return go.Figure(
        [areas, dot_outline, dots],
        go.Layout(
            map=dict(
                # Latitude and longitude lines only: the sea is the page color behind
                # the map. It is a file, not a dict, because Plotly reloads dict
                # styles on every update.
                style='/assets/map-style.json',
                center=dict(lat=25, lon=0),
                zoom=0,  # the bounds below raise this until the world fills the box
                # Just under 180: with exactly 180 both edges count as the same line.
                bounds=dict(west=-179.99, east=179.99, south=-80, north=84),
            ),
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor='rgba(0,0,0,0)',
            showlegend=False,
            hoverdistance=8,  # pixels, so dots don't cover the countries around them
            uirevision='keep',  # keep the user's zoom when colors change
        ),
    )


def recolor_map(theme, highlighted, metric=None):
    """Change only the colors of the map that is already on screen.

    highlighted has the countries that match the search, or is None without a
    search. On a heatmap the matches keep their color and the others fade.
    """
    colors = MAP_COLORS[theme]
    figure = Patch()
    areas, outline, dots = (figure['data'][i] for i in (AREA_TRACE, DOT_OUTLINE_TRACE, DOT_TRACE))
    if metric:
        colorscale = _heat_colorscale(theme)
        area_values, dot_values = _heat_values(AREAS, metric), _heat_values(DOTS, metric)
    else:
        colorscale = _colorscale(colors)
        area_values, dot_values = (_highlight_flags(countries, highlighted or []) for countries in (AREAS, DOTS))
    areas['z'], dots['marker']['color'] = area_values, dot_values
    areas['colorscale'] = dots['marker']['colorscale'] = colorscale
    areas['marker']['line']['color'] = outline['marker']['color'] = colors['border']

    fade = metric and highlighted is not None
    area_opacity, dot_opacity = (
        [1 if name in highlighted else FADED for name in countries['common_name']] if fade else 1
        for countries in (AREAS, DOTS)
    )
    areas['marker']['opacity'] = area_opacity
    outline['marker']['opacity'] = dots['marker']['opacity'] = dot_opacity
    areas['customdata'], dots['customdata'] = _hover_data(AREAS, metric), _hover_data(DOTS, metric)
    return figure


def world_map():
    return dcc.Graph(
        id='world-map',
        figure=build_map(),
        clear_on_unhover=True,
        responsive=True,
        config={'scrollZoom': True, 'displayModeBar': False},
        className='world-map',
    )

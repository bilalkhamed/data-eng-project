"""The world map: gray countries, with highlighted ones in green."""
import plotly.graph_objects as go
from dash import Patch, dcc

from ..config import MAP_COLORS
from ..data import AREAS, DOTS

# Position of each trace in the figure.
AREA_TRACE, DOT_OUTLINE_TRACE, DOT_TRACE = 0, 1, 2

HOVER_COLUMNS = ['common_name', 'flag_url', 'subregion']  # order used by assets/tooltip.js


def _highlight_flags(countries, highlighted):
    """1 for highlighted countries, 0 for the rest."""
    return countries['common_name'].isin(highlighted).astype(int).tolist()


def _colorscale(colors):
    return [[0, colors['land']], [1, colors['highlight']]]


def build_map(theme='light'):
    colors = MAP_COLORS[theme]
    shared = dict(zmin=0, zmax=1, colorscale=_colorscale(colors), showscale=False)
    areas = go.Choroplethmap(
        geojson='/assets/countries.geojson',  # loaded by the browser, so updates stay small
        locations=AREAS['common_name'].tolist(),
        z=_highlight_flags(AREAS, set()),
        customdata=AREAS[HOVER_COLUMNS].values.tolist(),
        marker=dict(line=dict(color=colors['border'], width=0.8)),
        hoverinfo='none',  # hides Plotly's own label but keeps hover events
        **shared,
    )
    position = dict(lat=DOTS['lat'].tolist(), lon=DOTS['long'].tolist(), mode='markers')
    dot_outline = go.Scattermap(**position, marker=dict(size=11, color=colors['border']), hoverinfo='skip')
    dots = go.Scattermap(
        **position,
        customdata=DOTS[HOVER_COLUMNS].values.tolist(),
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


def recolor_map(highlighted, theme):
    """Change only the colors of the map that is already on screen."""
    colors = MAP_COLORS[theme]
    figure = Patch()
    areas, outline, dots = (figure['data'][i] for i in (AREA_TRACE, DOT_OUTLINE_TRACE, DOT_TRACE))
    areas['z'] = _highlight_flags(AREAS, highlighted)
    areas['colorscale'] = _colorscale(colors)
    areas['marker']['line']['color'] = colors['border']
    outline['marker']['color'] = colors['border']
    dots['marker']['color'] = _highlight_flags(DOTS, highlighted)
    dots['marker']['colorscale'] = _colorscale(colors)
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

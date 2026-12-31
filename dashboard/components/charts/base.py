"""What every chart shares: the countries it shows, colors, axes and hover text."""
from dataclasses import dataclass
from typing import Callable

import pandas as pd
import plotly.graph_objects as go

from ...config import REGION_COLORS, RING_COLORS
from ...metrics import METRICS

FADED = 0.15  # opacity of countries that do not match the search
MAX_NAMES = 8  # more names than this on a chart would cover each other


@dataclass(frozen=True)
class Menu:
    """A menu of all the metrics. value is the first choice."""
    id: str
    label: str
    value: str


@dataclass(frozen=True)
class Switch:
    id: str
    label: str
    value: bool = False


@dataclass(frozen=True)
class Chart:
    """build(selection, *values) returns a title, a figure and a note.

    values are the choices in the chart's own controls. controls() returns those
    controls, each a Menu or a Switch.
    """
    name: str
    build: Callable
    controls: Callable = list
    picks_country: bool = True  # each mark is one country, and clicking it opens the side panel
    on_hover: tuple = ('tooltip', 'show')  # function in assets that gets the mark under the mouse
    hint: str = ''  # shown under the chart, but not on a downloaded image

    @property
    def id(self):
        return f'chart-{self.name}'


@dataclass(frozen=True)
class Selection:
    """What the user chose with the filters, the search box, the metric menu and the theme."""
    countries: pd.DataFrame
    metric: str
    theme: str = 'light'
    matches: frozenset | None = None  # countries that match the search, or None without one
    selected: str | None = None  # the country in the side panel

    def colors(self, countries):
        return countries['region'].map(REGION_COLORS[self.theme]).tolist()

    def opacities(self, countries, normal=1.0):
        if self.matches is None:
            return [normal] * len(countries)
        return [normal if name in self.matches else FADED for name in countries['common_name']]

    def marked(self, countries):
        """Countries to point out: the selected one and the ones searched for, unless there are many."""
        names = set(self.matches or ())
        if len(names) > MAX_NAMES:
            names = set()
        return countries[countries['common_name'].isin(names | {self.selected})]

    @property
    def ring(self):
        return RING_COLORS[self.theme]


def split_by_data(countries, *columns):
    """The countries that a chart can show, and a note about the ones it cannot."""
    has_data = countries[list(columns)].notna().all(axis=1)
    shown = countries[has_data]
    # Zero has no place on a log scale. Only places without people have it.
    logs = [column for column in columns if METRICS[column].log_scale]
    empty = (shown[logs] <= 0).any(axis=1)
    notes = []
    if missing := int((~has_data).sum()):
        notes.append(f'{missing} without data left out.')
    if uninhabited := int(empty.sum()):
        notes.append(f'{uninhabited} without people left out.')
    return shown[~empty], ' '.join(notes)


def count(countries):
    return '1 country' if len(countries) == 1 else f'{len(countries)} countries'


def hover_data(countries, *columns):
    """Name, flag, text and whether it is old data, in the order used by assets/tooltip.js."""
    metrics = [METRICS[column] for column in columns]
    return [
        [
            country['common_name'],
            country['flag_url'],
            '\n'.join([country['region'], *(f'{metric.label}: {metric.text_with_year(country)}' for metric in metrics)]),
            any(metric.is_old(country) for metric in metrics),
        ]
        for _, country in countries.iterrows()
    ]


def metric_axis(column, **options):
    metric = METRICS[column]
    keywords = getattr(metric.format, 'keywords', {})
    axis = dict(
        tickprefix=keywords.get('prefix', ''),
        ticksuffix='%' if keywords.get('suffix') == '%' else '',
        exponentformat='B',  # 10M and 1B instead of powers of ten
        minexponent=6,  # but 10,000 and not 10k
        separatethousands=True,
        zeroline=False,
    )
    if metric.log_scale:
        axis.update(type='log', dtick=1)
    return axis | options


def axis_title(column):
    metric = METRICS[column]
    return f'{metric.label} (log scale)' if metric.log_scale else metric.label


def see_through(color, opacity):
    red, green, blue = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return f'rgba({red},{green},{blue},{opacity})'


def figure(traces, margin=None, export_title=None, export_height=480, **layout):
    """Text and grid colors come from assets/charts.css, so they change together with the page.

    assets/export.js reads the title and height for a downloaded image.
    """
    return go.Figure(traces, go.Layout(
        template='none',
        meta=dict(title=export_title, height=export_height),
        margin=dict(l=8, r=8, t=8, b=8) | (margin or {}),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Montserrat, sans-serif', size=12),
        showlegend=False,
        hovermode='closest',
        **layout,
    ))


def empty_figure(text='No countries to show'):
    return figure(
        [],
        xaxis=dict(visible=False, fixedrange=True),
        yaxis=dict(visible=False, fixedrange=True),
        annotations=[dict(text=text, x=0.5, y=0.5, xref='paper', yref='paper', showarrow=False, font_size=14)],
    )


def rings(selection, x, y, names, size):
    """Circles with names around the countries to point out. The mouse goes through them."""
    return go.Scatter(
        x=x, y=y, text=names, mode='markers+text', textposition='top center', textfont=dict(size=12, weight=600),
        marker=dict(size=size, color='rgba(0,0,0,0)', line=dict(color=selection.ring, width=2)),
        hoverinfo='skip', cliponaxis=False,
    )

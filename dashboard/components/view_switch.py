"""Switch between the map and the charts. The model page is a third view, opened from the charts page."""
import dash_bootstrap_components as dbc
from dash import html

MAP, CHARTS, MODEL = 'map', 'charts', 'model'


def _option(value, label, icon):
    return {'value': value, 'label': html.Span([html.Span(className=f'control-icon {icon}'), html.Span(label, className='view-name')], className='view-option')}


def view_switch():
    return dbc.RadioItems(
        id='view', value=MAP, inline=True, class_name='view-switch',
        options=[_option(MAP, 'Map', 'icon-globe'), _option(CHARTS, 'Charts', 'icon-chart')],
        input_class_name='btn-check', label_class_name='view-label',
    )

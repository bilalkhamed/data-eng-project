"""Applies the filters. Everything that shows countries reads the store filtered-countries."""
from dash import Input, Output, State, ctx, no_update

from ..filters import FULL_RANGE, filter_countries, subregions_of
from ..groups import GROUPS
from ..heat import scale_of, value_at
from ..metrics import METRICS


def _range_text(metric, value_range):
    if value_range == FULL_RANGE:
        return 'Any value'
    scale = scale_of(metric)
    low, high = (metric.rounded_text(value_at(metric, percent / 100)) for percent in value_range)
    if value_range[0] == 0 and scale.below:
        low = f'≤ {low}'
    if value_range[1] == 100 and scale.above:
        high = f'≥ {high}'
    return f'{low} to {high}'


def _summary(regions, subregions, languages, groups, range_text):
    """The filters in words, such as "Asia · EU or NATO"."""
    choices = [regions, subregions, languages, [GROUPS[group] for group in groups or []], [range_text] if range_text else []]
    return ' · '.join(' or '.join(chosen) for chosen in choices if chosen)


def register(app):
    @app.callback(
        Output('filter-subregion', 'options'),
        Output('filter-subregion', 'value'),
        Input('filter-region', 'value'),
        State('filter-subregion', 'value'),
        prevent_initial_call=True,
    )
    def update_subregions(regions, chosen):
        options = subregions_of(regions)
        return options, [name for name in chosen or [] if name in options]

    @app.callback(
        Output('filter-range-field', 'hidden'),
        Output('filter-range-hint', 'hidden'),
        Output('filter-range-title', 'children'),
        Output('filter-range', 'value'),
        Input('color-metric', 'value'),
        Input('filter-clear', 'n_clicks'),
        prevent_initial_call=True,
    )
    def update_range(column, _clear):
        """Every metric has its own values, so a new one starts with the full range."""
        metric = METRICS.get(column)
        return metric is None, metric is not None, metric.label if metric else '', FULL_RANGE

    @app.callback(
        Output('filter-region', 'value'),
        Output('filter-group', 'value'),
        Output('filter-subregion', 'value', allow_duplicate=True),
        Output('filter-language', 'value'),
        Input('filter-clear', 'n_clicks'),
        prevent_initial_call=True,
    )
    def clear(_clicks):
        return [], [], [], []

    @app.callback(
        Output('filtered-countries', 'data'),
        Output('filter-status', 'children'),
        Output('filter-count', 'children'),
        Output('filter-range-text', 'children'),
        Output('filter-summary', 'children'),
        Input('filter-region', 'value'),
        Input('filter-subregion', 'value'),
        Input('filter-language', 'value'),
        Input('filter-group', 'value'),
        Input('filter-range', 'value'),
        State('color-metric', 'value'),
        State('filtered-countries', 'data'),
    )
    def apply(regions, subregions, languages, groups, value_range, column, current):
        metric = METRICS.get(column)
        names = filter_countries(regions, subregions, languages, groups, metric, value_range)
        in_use = [regions, subregions, languages, groups, metric and value_range != FULL_RANGE]
        count = sum(bool(used) for used in in_use) or ''
        if names is None:
            status = 'All countries'
        else:
            status = '1 country matches' if len(names) == 1 else f'{len(names)} countries match'
        changed = names if names != current or ctx.triggered_id is None else no_update
        range_text = _range_text(metric, value_range) if metric else ''
        used_range = f'{metric.label} {range_text}' if metric and value_range != FULL_RANGE else ''
        return changed, status, count, range_text, _summary(regions, subregions, languages, groups, used_range)

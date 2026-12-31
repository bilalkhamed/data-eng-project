"""Short explanations of terms, shown when the mouse is over a label."""
from .metrics import METRICS

EXPLANATIONS = {
    **{metric.label: metric.explanation for metric in METRICS.values()},
    # Shorter labels used at the top of the panel
    'GDP per person': METRICS['gdp_per_capita_ppp'].explanation,
    'HDI': 'Human Development Index. ' + METRICS['hdi'].explanation,
    'Happiness': METRICS['happiness_score'].explanation,
    # Geography and society
    'Landlocked': 'Has no coast on the ocean.',
    'Sovereign state': 'Governs itself, rather than being a territory of another country.',
    'Disputed': 'Whether it exists as a country, or who governs it, is not agreed internationally.',
    'People': 'What people from there are called.',
    # Codes
    'ISO alpha-2': 'Two-letter international country code.',
    'ISO alpha-3': 'Three-letter international country code.',
    'ISO numeric': 'Three-digit international country code.',
    'Olympics (IOC)': 'Code used by the International Olympic Committee.',
    'FIFA': 'Code used in international football.',
    'FIPS': 'Older country code of the United States government.',
    'GEC': 'Code of the United States government that replaced FIPS.',
    'Car sign': 'Letters on vehicles that are driven abroad.',
}

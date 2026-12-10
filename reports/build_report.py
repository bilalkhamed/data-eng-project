"""Build the final project report (report.pdf at the repo root).

Run from the repo root after running notebooks/data-visualization.ipynb,
which saves the chart images to reports/figures/:

    pip install reportlab matplotlib
    python reports/build_report.py

All numbers in the text are taken from the notebook outputs. The coverage
and year tables are recomputed from data/enriched-data.csv, so they stay in
sync with the data.
"""
from pathlib import Path

import matplotlib
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT / 'reports' / 'figures'
OUT = ROOT / 'report.pdf'

# DejaVu ships with matplotlib, so the fonts (and symbols like rho, x, minus) work everywhere
FONT_DIR = Path(matplotlib.get_data_path()) / 'fonts' / 'ttf'
pdfmetrics.registerFont(TTFont('DejaVu', FONT_DIR / 'DejaVuSans.ttf'))
pdfmetrics.registerFont(TTFont('DejaVu-Bold', FONT_DIR / 'DejaVuSans-Bold.ttf'))
pdfmetrics.registerFont(TTFont('DejaVu-Oblique', FONT_DIR / 'DejaVuSans-Oblique.ttf'))
pdfmetrics.registerFont(TTFont('DejaVu-BoldOblique', FONT_DIR / 'DejaVuSans-BoldOblique.ttf'))
pdfmetrics.registerFont(TTFont('DejaVuMono', FONT_DIR / 'DejaVuSansMono.ttf'))
pdfmetrics.registerFontFamily('DejaVu', normal='DejaVu', bold='DejaVu-Bold',
                              italic='DejaVu-Oblique', boldItalic='DejaVu-BoldOblique')

ACCENT = colors.HexColor('#257de0')
DARK = colors.HexColor('#222222')
MUTED = colors.HexColor('#666666')
RULE = colors.HexColor('#d9d9d9')
HEADER_BG = colors.HexColor('#eef3fb')

base = getSampleStyleSheet()
S = {
    'title': ParagraphStyle('title', parent=base['Title'], fontName='DejaVu-Bold', fontSize=22, leading=27,
                            textColor=DARK, spaceAfter=6),
    'subtitle': ParagraphStyle('subtitle', fontName='DejaVu', fontSize=11, leading=15, textColor=MUTED,
                               alignment=TA_CENTER, spaceAfter=4),
    'h1': ParagraphStyle('h1', fontName='DejaVu-Bold', fontSize=15, leading=19, textColor=DARK,
                         spaceBefore=14, spaceAfter=6),
    'h2': ParagraphStyle('h2', fontName='DejaVu-Bold', fontSize=11.5, leading=15, textColor=ACCENT,
                         spaceBefore=10, spaceAfter=4),
    'body': ParagraphStyle('body', fontName='DejaVu', fontSize=9.5, leading=13.5, textColor=DARK, spaceAfter=6),
    'small': ParagraphStyle('small', fontName='DejaVu', fontSize=8.5, leading=11.5, textColor=MUTED, spaceAfter=4),
    'caption': ParagraphStyle('caption', fontName='DejaVu-Oblique', fontSize=8.5, leading=11, textColor=MUTED,
                              alignment=TA_CENTER, spaceBefore=2, spaceAfter=8),
    'cell': ParagraphStyle('cell', fontName='DejaVu', fontSize=7.8, leading=10, textColor=DARK),
    'cellb': ParagraphStyle('cellb', fontName='DejaVu-Bold', fontSize=7.8, leading=10, textColor=DARK),
    'question': ParagraphStyle('question', fontName='DejaVu-Bold', fontSize=10, leading=13.5, textColor=DARK,
                               spaceAfter=4),
}

CONTENT_WIDTH = A4[0] - 4 * cm


def p(text, style='body'):
    return Paragraph(text, S[style])


def code(text):
    return f'<font face="DejaVuMono" size="8.5">{text}</font>'


def bullets(items):
    return ListFlowable([ListItem(p(t), leftIndent=12) for t in items],
                        bulletType='bullet', start='•', leftIndent=12, bulletFontName='DejaVu',
                        bulletFontSize=9)


def table(rows, widths, header=True):
    data = [[Paragraph(str(c), S['cellb' if header and i == 0 else 'cell']) for c in row]
            for i, row in enumerate(rows)]
    t = Table(data, colWidths=[w * CONTENT_WIDTH for w in widths], repeatRows=1 if header else 0)
    style = [
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW', (0, 0), (-1, -1), 0.4, RULE),
        ('TOPPADDING', (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING', (0, 0), (-1, -1), 4),
        ('RIGHTPADDING', (0, 0), (-1, -1), 4),
    ]
    if header:
        style += [('BACKGROUND', (0, 0), (-1, 0), HEADER_BG), ('LINEBELOW', (0, 0), (-1, 0), 0.8, ACCENT)]
    t.setStyle(TableStyle(style))
    return t


def figure(name, caption, max_height=9 * cm):
    path = FIG_DIR / name
    w, h = ImageReader(str(path)).getSize()
    width = CONTENT_WIDTH
    height = width * h / w
    if height > max_height:
        height = max_height
        width = height * w / h
    return [Image(str(path), width=width, height=height), p(caption, 'caption')]


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont('DejaVu', 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.2 * cm, 'Data Engineering Project: Countries of the World')
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f'Page {doc.page}')
    canvas.restoreState()


# ---------------------------------------------------------------- data for the tables
df = pd.read_csv(ROOT / 'data' / 'enriched-data.csv', keep_default_na=False, na_values=[''],
                 dtype={'alpha_2': 'string', 'alpha_3': 'string', 'ccn3': 'string'}, index_col=0)
INDICATORS = ['gdp_ppp', 'gdp_per_capita_ppp', 'life_expectancy', 'internet_users_pct',
              'urban_population_pct', 'hdi', 'happiness_score']
n_sov = int(df['sovereign'].sum())
n_terr = int((~df['sovereign']).sum())

story = []

# ---------------------------------------------------------------- title
story += [
    Spacer(1, 1.5 * cm),
    p('Countries of the World', 'title'),
    p('Data Engineering Project: Final Report', 'subtitle'),
    p('Extraction, profiling, cleaning, enrichment and exploratory analysis of 254 countries and territories',
      'subtitle'),
    Spacer(1, 0.6 * cm),
]

story += [p('Contents', 'h2'), table([
    ['#', 'Section'],
    ['1', 'Introduction and data source'],
    ['2', 'Pipeline overview'],
    ['3', 'Data profiling findings'],
    ['4', 'Data cleaning decisions'],
    ['5', 'Data enrichment: sources and coverage'],
    ['6', 'Feature engineering, baseline model and dashboard (Milestone 2)'],
    ['7', 'Analytical findings (7 questions)'],
    ['8', 'Data ethics'],
    ['9', 'Limitations and conclusion'],
    ['10', 'AI usage disclosure'],
], [0.08, 0.92])]

# ---------------------------------------------------------------- 1. intro
story += [
    p('1. Introduction and data source', 'h1'),
    p('This project builds a reproducible data pipeline about the countries of the world, from a raw API '
      'response to an analysis-ready dataset, and uses it to answer seven questions about geography, wealth, '
      'health, happiness and internet access.'),
    p('<b>Primary source.</b> Country data comes from the <b>REST Countries API (v5)</b> at '
      f'{code("api.restcountries.com/countries/v5")}. It requires an API key, which is read from a '
      f'{code(".env")} file (a template is in {code(".env.example")}) and never committed. The API reports '
      '<b>254</b> entities in total, so the data was downloaded in three pages of up to 100 records and saved '
      f'as {code("data/raw/countries.json")} (254 rows, 34 nested fields).'),
    p('<b>Secondary source.</b> Socio-economic indicators come from <b>Our World in Data</b> (OWID), which '
      'republishes official World Bank, UN, UNDP, ITU and World Happiness Report series under the CC BY 4.0 '
      'licence, with no API key. Map shapes come from the public-domain <b>Natural Earth</b> 1:110m '
      'countries layer.'),
    p('The 254 rows are not all countries: they are <b>193 UN members</b>, <b>2 UN observers</b> (Palestine, '
      'Vatican City), <b>6 disputed or partially recognised</b> sovereign entities (Abkhazia, Kosovo, Northern '
      'Cyprus, Somaliland, South Ossetia, Taiwan) and <b>53 dependencies and territories</b>. The report '
      'says "countries" for short, but this mix matters for every statistic below.'),
]

# ---------------------------------------------------------------- 2. pipeline
story += [
    p('2. Pipeline overview', 'h1'),
    p(f'Each step is one Jupyter notebook in {code("notebooks/")}. Each reads the previous step\'s file from '
      f'{code("data/")} and writes the next one, so the whole pipeline can be re-run in order.'),
    table([
        ['Step', 'Notebook', 'Input', 'Output', 'What it does'],
        ['1. Extraction', 'data-extraction.ipynb', 'REST Countries API', 'raw/countries.json',
         'Downloads all 254 records in 3 paginated requests.'],
        ['2. Flattening', 'flattening.ipynb', 'raw/countries.json', 'flattened-data.csv',
         'Turns 34 nested fields into 85 flat columns (names, codes, capitals, currencies, languages, '
         'memberships, flags, ...). Empty lists and dicts become missing values.'],
        ['3. Profiling', 'data-profiling.ipynb', 'flattened-data.csv', 'findings only',
         'Checks types, duplicates, missing values, ranges, referential integrity and distributions.'],
        ['4. Cleaning', 'data-cleaning.ipynb', 'flattened-data.csv', 'cleaned-data.csv',
         'Applies the one fix found in profiling and re-checks the rest as assertions.'],
        ['5. Enrichment', 'data-enrichment.ipynb', 'cleaned-data.csv + OWID', 'enriched-data.csv',
         'Adds 7 indicators (each with its year), giving 99 columns.'],
        ['6. Visualization', 'data-visualization.ipynb', 'enriched-data.csv', 'reports/figures/*.png',
         'Answers 7 questions with charts and supporting statistics.'],
    ], [0.12, 0.25, 0.17, 0.19, 0.27]),
    Spacer(1, 4),
    p(f'All files are read with the same options: {code("keep_default_na=False")} (otherwise Namibia\'s '
      f'ISO code {code("NA")} would become a missing value), {code("na_values=[\'\']")}, and ISO codes kept '
      f'as strings so that {code("ccn3")} keeps its leading zeros.', 'small'),
]

# ---------------------------------------------------------------- 3. profiling
story += [
    p('3. Data profiling findings', 'h1'),
    p(f'Profiling ({code("data-profiling.ipynb")}) ran on the flattened file: <b>254 rows x 85 columns</b>.'),
    bullets([
        '<b>No duplicates.</b> uuid, common name and official name are unique for all 254 rows; alpha-2, '
        'alpha-3 and ccn3 are unique wherever present.',
        '<b>Missing values: 40 of 85 columns</b> have at least one gap. The largest are dependency type '
        '(79.1 %, only dependencies have one), parent codes (78.3 %), alternate names (36.2 %), borders '
        '(33.9 %, islands have no land neighbours) and Gini coefficient (32.7 %).',
        '<b>Missing ISO codes.</b> 4 partially recognised states (Abkhazia, Northern Cyprus, Somaliland, '
        'South Ossetia) have ISO status "unassigned" and therefore no codes or flag emoji. Kosovo has the '
        'user-assigned codes XK / UNK.',
        '<b>Missing subregion:</b> 5 rows, all in the Antarctic region. <b>Missing government type:</b> 16 rows, '
        '15 of them territories or uninhabited islands, plus Ireland (a source omission). <b>Missing capital:</b> '
        '5 rows (Antarctica, Bouvet Island, Heard Island, US Minor Outlying Islands and Macau).',
        '<b>Valid ranges.</b> Population is never negative (only Bouvet Island and Heard Island have 0), every '
        'area is positive, latitudes run from -90 to 78 and longitudes from -176.2 to 178.1, and every ccn3 is '
        '3 digits.',
        '<b>Referential integrity.</b> All 165 country codes used in the borders column exist in alpha_3.',
        '<b>Skewed distributions.</b> Population (skew 9.47; mean 31.8 M vs median 4.9 M) and area (skew 5.89; '
        'mean 592,000 km² vs median 63,000 km²) span many orders of magnitude, from Vatican City (0.44 km², '
        '882 people) to Russia (17.1 M km²) and India (1.43 billion). Both look close to bell-shaped on a log '
        'scale, so the analysis uses log scales and medians.',
        '<b>Regions.</b> Africa 60, Americas 56, Europe 54, Asia 52, Oceania 27, Antarctic 5. Asia holds 58.8 % '
        'of the total population.',
    ]),
]

# ---------------------------------------------------------------- 4. cleaning
story += [
    p('4. Data cleaning decisions', 'h1'),
    p('Profiling showed the data is already clean, so cleaning is deliberately minimal.'),
    bullets([
        '<b>One fix:</b> the 5 missing subregions are filled with "Antarctic". The notebook first asserts that '
        'every missing subregion is in the Antarctic region, so a future gap elsewhere would fail loudly '
        'instead of being mislabelled.',
        '<b>All other missing values are kept as NaN on purpose.</b> In almost every case the value is '
        'missing because the real-world thing does not exist: sovereign states have no parent country, '
        'islands have no borders, uninhabited places have no capital, currency, language or demonym, and '
        'unrecognised states have no ISO code. Filling these would mean inventing facts.',
        '<b>Source omissions are not patched either</b> (Ireland\'s government type, the car signs of North '
        'Korea and South Sudan). Filling them from other websites was tried and then reverted, because it '
        'mixed sources and added values that are not in the dataset. NaN correctly means "unknown".',
        '<b>Checks as assertions.</b> Shape stays 254 x 85, identifiers stay unique, ranges stay valid, all '
        'border codes still resolve, and the region set is unchanged. After cleaning, 39 columns still have '
        'documented, intentional gaps.',
    ]),
]

# ---------------------------------------------------------------- 5. enrichment
coverage_rows = [['Indicator (column)', 'Original source', 'All 254', f'Sovereign ({n_sov})',
                  f'Terr. ({n_terr})', 'Years']]
SOURCES = {
    'gdp_ppp': 'World Bank WDI (GDP, PPP, const. 2021 int-$)',
    'gdp_per_capita_ppp': 'World Bank WDI (GDP per capita, PPP)',
    'life_expectancy': 'UN World Population Prospects',
    'internet_users_pct': 'ITU via World Bank (% of population)',
    'urban_population_pct': 'UN DESA World Urbanization Prospects',
    'hdi': 'UNDP Human Development Report',
    'happiness_score': 'World Happiness Report (Gallup, 0-10)',
}
for col in INDICATORS:
    years = df[f'{col}_year'].dropna().astype(int)
    all_n = df[col].notna().sum()
    sov_n = df.loc[df['sovereign'], col].notna().sum()
    terr_n = df.loc[~df['sovereign'], col].notna().sum()
    yr = f'{years.min()}' if years.min() == years.max() else f'{years.min()}-{years.max()}'
    coverage_rows.append([code(col), SOURCES[col], f'{all_n} ({all_n / len(df):.1%})',
                          f'{sov_n} ({sov_n / n_sov:.1%})', f'{terr_n}', yr])

story += [
    p('5. Data enrichment: sources and coverage', 'h1'),
    p(f'{code("data-enrichment.ipynb")} adds <b>7 indicators</b> from Our World in Data. OWID was chosen over '
      'calling the World Bank, UNDP and World Happiness Report separately because it is one free source with '
      'one format, every file is keyed by ISO alpha-3 codes (the happiness report itself only uses country '
      'names), and it uses UN population estimates that cover more territories than the World Bank series. '
      f'The downloaded files and their metadata are kept as a snapshot in {code("data/raw/owid/")}, so the '
      'notebook gives the same result offline.'),
    p('<b>Joining.</b> Rows are joined on alpha-3 codes only, never on names. Three OWID codes are mapped by '
      'hand: OWID_KOS to Kosovo (UNK), and OWID_CYN / OWID_SML to Northern Cyprus and Somaliland. Regional '
      'aggregates ("World", income groups) match no code and drop out. An assertion checks that every '
      'country-level code in the source files matched a row.'),
    p('<b>Latest-year rule.</b> For each indicator and country the most recent year with a value is kept, and '
      f'that year is stored in a companion {code("&lt;column&gt;_year")} column, because the latest year '
      'differs between countries. <b>10-year age rule:</b> a value more than 10 years older than the '
      'indicator\'s newest year is dropped. This removed, for example, internet use of 0 % from 1990 for '
      'American Samoa, the Northern Mariana Islands and Turks and Caicos, plus North Korea (2004) and Samoa '
      '(2014), and happiness scores for Cuba and Guyana (2011) and Djibouti (2014).'),
    p('<b>Validation.</b> Every value is in its valid range (HDI 0-1, percentages 0-100, life expectancy '
      '20-100, happiness 0-10), and implied GDP per capita (GDP / population) matches the published figure '
      'with a median ratio of 1.00.'),
    KeepTogether([p('Coverage of each new indicator', 'h2'),
                  table(coverage_rows, [0.25, 0.27, 0.13, 0.13, 0.11, 0.11])]),
    Spacer(1, 4),
    p('Gaps are kept as NaN and are not random: they are concentrated in territories (13 of 53 have no '
      'indicator at all), uninhabited places, partially recognised states, small island states and countries '
      'in conflict or isolation (for example GDP is missing for Cuba, Eritrea, North Korea, South Sudan, '
      'Venezuela and Yemen). Values older than 2020 remain for 20 internet and 10 happiness entries, and their '
      'year columns make them visible.', 'small'),
]

# ---------------------------------------------------------------- 6. milestone 2 placeholder
story += [
    p('6. Feature engineering, baseline model and dashboard (Milestone 2)', 'h1'),
    p('<i>This section is reserved for the Milestone 2 work, which is not yet in the repository: at least '
      'five engineered features (for example population density, number of official languages, number of '
      'bordering countries), a baseline model with its evaluation, and the interactive dashboard. It will be '
      'filled in, with feature descriptions and model results, once that code is added.</i>'),
]

# ---------------------------------------------------------------- 7. findings
story += [PageBreak(), p('7. Analytical findings', 'h1'),
          p(f'All charts come from {code("data-visualization.ipynb")}. Each region keeps the same color and marker '
            'shape in every chart. In bubble charts the bubble area is proportional to population on one fixed '
            'scale. Correlations are Pearson r on the log scale shown, with Spearman ρ as a check that does not '
            'depend on extreme values.')]

FINDINGS = [
    ('Q1. Is there a link between a country\'s size and its population?', 'q1-population-vs-area.png',
     'Figure 1. Population vs area (log-log), 252 entities with non-zero population.',
     'Yes, a strong one: r = 0.81 between log area and log population (Spearman ρ = 0.84, n = 252). The fitted '
     'slope is 0.76, so 10x the area brings only about 5.7x the population: large countries tend to be less '
     'dense. Greenland and the Antarctic territories (mostly ice) sit far below the line, city-states such as '
     'Singapore and Vatican City far above it.'),
    ('Q2. How are population and area spread across regions?', 'q2-population-area-by-region.png',
     'Figure 2. Population and area by region (log scale, Antarctic excluded).',
     'Asia has the highest median population (14.9 M) ahead of Africa (12.5 M), while Oceania (46,000) and the '
     'Americas (410,000) have tiny medians because of their many small islands. Africa has the largest median '
     'area (266,834 km²) and Oceania the smallest (464 km²). The Americas show the widest spread, from Canada '
     'to Caribbean islands; Asia alone holds 58.8 % of the population.'),
    ('Q3. Which countries start the week on Monday, Sunday or Saturday?', 'q3-week-start-map.png',
     'Figure 3. First day of the week (Natural Earth 1:110m shapes; all 176 shapes matched).',
     'Monday is the norm for 232 of 254 entities. 21 start on Sunday, forming a block across most of the '
     'Arab world plus Israel, and the United States, Canada and Brazil in the Americas (also Nepal, '
     'Bangladesh, Malaysia, Maldives). Iran is the only one that starts on Saturday.'),
    ('Q4. Does wealth buy a longer life?', 'q4-gdp-vs-life-expectancy.png',
     'Figure 4. Life expectancy vs GDP per capita (PPP, log), bubble size = population, n = 199.',
     'Wealth and life expectancy go closely together: r = 0.85 (ρ = 0.86, n = 199), with about +12 years for '
     'every 10x GDP per capita. The richest quarter of countries has a median of 82.1 years against 65.9 in '
     'the poorest quarter. India and China sit close to the line; Nigeria (54.5 years at $8,145) sits well '
     'below. This is a correlation, not proof of cause.'),
    ('Q5. Does money buy happiness, and which countries beat the trend?', 'q5-gdp-vs-happiness.png',
     'Figure 5. Happiness score vs GDP per capita, with the 6 largest positive and negative residuals labelled, '
     'n = 158.',
     'Income explains about 65 % of the variation in happiness (r = 0.81, r² = 0.65), about +1.85 points per '
     '10x GDP per capita. Mozambique (+1.68), Costa Rica (+1.39), Belize, Kosovo, Nicaragua and El Salvador '
     'are happier than their income predicts (four of six in Latin America); Afghanistan (1.45, -2.45 below '
     'the line), Botswana, Egypt, Lebanon, Sri Lanka and Zimbabwe are less happy.'),
    ('Q6. Do densely populated countries have more internet access?', 'q6-density-vs-internet.png',
     'Figure 6. Internet users (% of population) vs population density (log), n = 208.',
     'No: r = 0.14 (ρ = 0.13, n = 208). The median internet share is 81.8 % in the least dense quarter and '
     '83.6 % in the densest, with no trend in between. Income is what matters: log GDP per capita correlates '
     'with internet use at r = 0.86. Bangladesh, the densest large country (1,151 people per km²), is at only '
     '53.4 %.'),
    ('Q7. Do landlocked countries have lower GDP?', 'q7-landlocked-vs-coastal-gdp.png',
     'Figure 7. GDP per capita (PPP, log), coastal vs landlocked, points colored by region.',
     'On average yes: the median GDP per capita is $20,025 for 157 coastal countries and $14,042 for 42 '
     'landlocked ones (1.4x). The gap is larger within regions, for example Africa $6,194 vs $2,980 and Asia '
     '$24,401 vs $14,183, because rich landlocked European states (Luxembourg $127,421, Switzerland $85,732) '
     'pull the overall landlocked median up.'),
]
for i, (question, img, caption, text) in enumerate(FINDINGS):
    block = [p(question, 'question'), *figure(img, caption), p(text)]
    story.append(KeepTogether(block))
    story.append(Spacer(1, 6))

# ---------------------------------------------------------------- 8. ethics
story += [
    p('8. Data ethics', 'h1'),
    p('Country data looks neutral, but several of its choices are political or uneven. First, the data is '
      '<b>not one snapshot in time</b>: population comes from the API at download time, while each indicator '
      'uses its own latest year (GDP 2022-2025, life expectancy 2023, happiness as old as 2015 for Puerto Rico, '
      'Somaliland and Suriname), so comparing two countries can mean comparing two different years; we keep '
      'every value\'s year and drop values over 10 years older than the newest, but some staleness remains. '
      'Second, the list of "countries" is itself contested: <b>Western Sahara</b> is recorded as a non-sovereign '
      'territory of dependency type "disputed", with no government type and no indicators, <b>Taiwan</b> is listed as a '
      'sovereign but disputed state that the World Bank and UNDP do not report on (so it has no GDP or HDI), '
      'and Kosovo, Abkhazia, South Ossetia, Northern Cyprus and Somaliland are partially recognised; including, '
      'excluding or labelling these rows is a political decision, and we follow the source rather than take '
      'a side. Third, <b>region labels are not neutral</b>: the source puts Cyprus and the whole of Russia in Europe but '
      'Georgia and Turkey in Asia, and the Caribbean under "Americas", reflects one classification among several, and grouping by '
      'region can hide large differences inside it. Finally, <b>missing data is not random</b>: indicators are '
      'thinnest for small island states, territories, unrecognised states and countries in conflict or under '
      'sanctions (no GDP for Eritrea, South Sudan, Yemen or North Korea; happiness covers only 14 % of '
      'Oceania\'s sovereign states). Any chart or model that drops missing rows therefore speaks mostly for '
      'larger, richer and more stable countries, and its conclusions should not be applied to the places that '
      'are left out.'),
]

# ---------------------------------------------------------------- 9. limitations and conclusion
story += [
    p('9. Limitations and conclusion', 'h1'),
    p('Limitations', 'h2'),
    bullets([
        'Mixed reference years across indicators and countries (see Section 8).',
        'Rows with missing indicators are excluded from each chart, so sample sizes differ (158 to 252) '
        'and the excluded rows are not random.',
        'All findings are correlations between countries; they do not show cause, and they describe country '
        'averages, not individuals inside a country.',
        'Countries are counted equally regardless of population, except in the bubble charts, which show '
        'population as bubble size.',
        'The data reflects the REST Countries API and OWID snapshots taken for this project; both are updated '
        'over time.',
    ]),
    p('Conclusion', 'h2'),
    p('The pipeline turns a nested API response into a clean, documented, enriched table of 254 entities and '
      '99 columns, with every decision either asserted in code or explained. The data needed only one fix; '
      'the more important work was deciding not to invent values and recording why each gap exists. The '
      'analysis shows that income is the strongest common thread: it tracks life expectancy (r = 0.85), '
      'happiness (r = 0.81) and internet use (r = 0.86), while population density does not explain internet '
      'access at all (r = 0.14). Size and population are strongly linked, and being landlocked goes with lower '
      'income, most clearly in Africa. These results, and the gaps that shape them, are the starting point for '
      'the feature engineering, baseline model and dashboard of Milestone 2.'),
]

# ---------------------------------------------------------------- 10. AI disclosure
story += [
    p('10. AI usage disclosure', 'h1'),
    p('AI assistance (Claude) was used for writing and reviewing notebook code and documentation and for '
      'drafting this report; all numbers come from the notebook outputs. The transcripts are in '
      f'{code("/ai-logs/")} (Milestone 2: {code("/ai-logs/milestone2/")}).'),
]

doc = SimpleDocTemplate(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                        topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                        title='Countries of the World: Final Report', author='Data Engineering Project')
doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
print('Saved', OUT)

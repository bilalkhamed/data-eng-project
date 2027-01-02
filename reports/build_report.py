"""Build the final project report (report.pdf at the repo root).

Run from the repo root after running the notebooks, which save the chart
images to reports/figures/ and the model's results to data/:

    pip install reportlab matplotlib
    python reports/build_report.py

All numbers in the text are taken from the notebook outputs. The coverage
and year tables, the model's metrics and the counts of old values are
recomputed from the files in data/, so they stay in sync with the data.
"""
import ast
import json
import sys
from pathlib import Path

import matplotlib
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, NextPageTemplate, PageBreak,
                                PageTemplate, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle)
from reportlab.platypus.frames import Frame
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parents[1]
sys.path.append(str(ROOT))  # utilities.py is in the repo root
from utilities import load_data, without_uk_parts  # noqa: E402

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

# dark green theme (same shades as make_profiling_figures.py)
GREEN_900 = colors.HexColor('#0b3d2e')
GREEN_700 = colors.HexColor('#1b5e3f')
GREEN_500 = colors.HexColor('#2e8b57')
GREEN_300 = colors.HexColor('#7fbf95')
GREEN_100 = colors.HexColor('#d7ecdf')
GREEN_50 = colors.HexColor('#eef6f1')
ACCENT = GREEN_700
DARK = colors.HexColor('#1f2a24')
MUTED = colors.HexColor('#5b6b62')
RULE = colors.HexColor('#cfe0d6')
HEADER_BG = GREEN_100

COURSE = 'Data Engineering (14260)'
TEAM = ['Bilal Hamed', 'Omar Abdelnabi', 'Hussein Kayyali']
INSTRUCTOR = 'Dr. Bushra Alhijawi'
REPO = 'https://github.com/bilalkhamed/data-eng-project'

base = getSampleStyleSheet()
S = {
    'title': ParagraphStyle('title', parent=base['Title'], fontName='DejaVu-Bold', fontSize=22, leading=27,
                            textColor=DARK, spaceAfter=6),
    'subtitle': ParagraphStyle('subtitle', fontName='DejaVu', fontSize=11, leading=15, textColor=MUTED,
                               alignment=TA_CENTER, spaceAfter=4),
    'h1': ParagraphStyle('h1', fontName='DejaVu-Bold', fontSize=15, leading=19, textColor=GREEN_900,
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
for _name in ('h1', 'h2', 'question'):
    S[_name].keepWithNext = 1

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
    canvas.setFillColor(GREEN_900)
    canvas.rect(0, A4[1] - 0.45 * cm, A4[0], 0.45 * cm, stroke=0, fill=1)
    canvas.setStrokeColor(GREEN_300)
    canvas.setLineWidth(0.5)
    canvas.line(2 * cm, 1.55 * cm, A4[0] - 2 * cm, 1.55 * cm)
    canvas.setFont('DejaVu', 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(2 * cm, 1.2 * cm, 'Countries of the World: Final Report')
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f'Page {doc.page}')
    canvas.restoreState()


def on_cover(canvas, doc):
    w, h = A4
    canvas.saveState()
    canvas.setFillColor(GREEN_900)
    canvas.rect(0, 0, w, h, stroke=0, fill=1)
    canvas.setFillColor(GREEN_700)
    canvas.rect(0, 0, w, 7.2 * cm, stroke=0, fill=1)
    canvas.setFillColor(GREEN_500)
    canvas.rect(2 * cm, h - 9.3 * cm, 3 * cm, 0.18 * cm, stroke=0, fill=1)

    canvas.setFillColor(GREEN_300)
    canvas.setFont('DejaVu-Bold', 10)
    canvas.drawString(2 * cm, h - 5 * cm, 'DATA ENGINEERING  ·  FINAL PROJECT REPORT')
    canvas.setFillColor(colors.white)
    canvas.setFont('DejaVu-Bold', 34)
    canvas.drawString(2 * cm, h - 6.7 * cm, 'Countries of the World')
    canvas.setFont('DejaVu', 13)
    canvas.setFillColor(GREEN_100)
    canvas.drawString(2 * cm, h - 8.1 * cm, 'A data pipeline from the REST Countries API to analysis-ready data')

    y = 5.6 * cm
    canvas.setFont('DejaVu-Bold', 9)
    canvas.setFillColor(GREEN_300)
    canvas.drawString(2 * cm, y, 'PREPARED BY')
    canvas.drawString(10.5 * cm, y, 'DETAILS')
    canvas.setFont('DejaVu', 10.5)
    canvas.setFillColor(colors.white)
    for i, name in enumerate(TEAM):
        canvas.drawString(2 * cm, y - 0.65 * cm - i * 0.55 * cm, name)
    details = [f'Course: {COURSE}', f'Instructor: {INSTRUCTOR}']
    for i, line in enumerate(details):
        canvas.drawString(10.5 * cm, y - 0.65 * cm - i * 0.55 * cm, line)
    canvas.setFont('DejaVu', 9)
    canvas.setFillColor(GREEN_100)
    canvas.drawString(2 * cm, 1.6 * cm, f'Repository: {REPO}')
    canvas.linkURL(REPO, (2 * cm, 1.4 * cm, 14 * cm, 2 * cm))
    canvas.restoreState()


class ReportDoc(SimpleDocTemplate):
    """Adds every h1 / h2 heading to the table of contents."""

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and flowable.style.name in ('h1', 'h2', 'question'):
            level = 0 if flowable.style.name == 'h1' else 1
            text = flowable.getPlainText()
            key = f'h{self.seq.nextf("heading")}'
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(text, key, level=level, closed=level > 0)
            self.notify('TOCEntry', (level, text, self.page, key))


# ---------------------------------------------------------------- data for the tables
df = load_data(ROOT / 'data' / 'enriched-data.csv')
INDICATORS = ['gdp_ppp', 'gdp_per_capita_ppp', 'life_expectancy', 'internet_users_pct',
              'urban_population_pct', 'hdi', 'happiness_score']
n_sov = int(df['sovereign'].sum())
n_terr = int((~df['sovereign']).sum())

story = []

# ---------------------------------------------------------------- cover (drawn by on_cover) + contents
toc = TableOfContents()
toc.levelStyles = [
    ParagraphStyle('toc1', fontName='DejaVu-Bold', fontSize=10.5, leading=14, textColor=GREEN_900,
                   leftIndent=0, firstLineIndent=0, spaceBefore=4),
    ParagraphStyle('toc2', fontName='DejaVu', fontSize=9, leading=11, textColor=DARK,
                   leftIndent=18, firstLineIndent=0, spaceBefore=0),
]
toc.dotsMinLevel = 0

story += [
    Spacer(1, 1), NextPageTemplate('content'), PageBreak(),
    Paragraph('Contents', ParagraphStyle('contents', parent=S['title'], textColor=GREEN_900, alignment=0,
                                         spaceAfter=14)),
    toc,
    PageBreak(),
]

# ---------------------------------------------------------------- 1. intro
story += [
    p('1. Introduction and data source', 'h1'),
    p('This project builds a reproducible data pipeline about the countries of the world, from a raw API '
      'response to an analysis-ready dataset. It uses the data to answer seven questions about geography, wealth, '
      'health, happiness and internet access, and to predict how happy a country is.'),
    p('<b>Primary source.</b> Country data comes from the <b>REST Countries API (v5)</b> at '
      f'{code("api.restcountries.com/countries/v5")}. It requires an API key, which is read from a '
      f'{code(".env")} file (a template is in {code(".env.example")}) and never committed. The API reports '
      '<b>258</b> entities in total, so the data was downloaded in three pages of up to 100 records and saved '
      f'as {code("data/raw/countries.json")} (258 rows, 35 nested fields).'),
    p('<b>Secondary source.</b> Socio-economic indicators come from <b>Our World in Data</b> (OWID), which '
      'republishes official World Bank, UN, UNDP, ITU and World Happiness Report series under the CC BY 4.0 '
      'licence, with no API key. Map shapes come from the public-domain <b>Natural Earth</b> 1:110m '
      'countries layer.'),
    p('The 258 rows are not all countries: they are <b>193 UN members</b>, <b>2 UN observers</b> (Palestine, '
      'Vatican City), <b>6 disputed or partially recognised</b> sovereign entities (Abkhazia, Kosovo, Northern '
      'Cyprus, Somaliland, South Ossetia, Taiwan) and <b>57 dependencies and territories</b>. The report '
      'says "countries" for short, but this mix matters for every statistic below.'),
]

# ---------------------------------------------------------------- 2. pipeline
story += [
    p('2. Pipeline overview', 'h1'),
    p(f'Each step is one Jupyter notebook in {code("notebooks/")}. Each reads the previous step\'s file from '
      f'{code("data/")} and writes the next one, so the whole pipeline can be re-run in order.'),
    table([
        ['Step', 'Notebook', 'Input', 'Output', 'What it does'],
        ['1. Extraction', '01-data-extraction.ipynb', 'REST Countries API', 'raw/countries.json',
         'Downloads all 258 records in 3 paginated requests.'],
        ['2. Flattening', '02-data-flattening.ipynb', 'raw/countries.json', 'flattened-data.csv',
         'Turns 35 nested fields into 89 flat columns (names, codes, capitals, currencies, languages, '
         'memberships, flags, ...). Empty lists and dicts become missing values.'],
        ['3. Profiling', '03-data-profiling.ipynb', 'flattened-data.csv', 'findings only',
         'Checks types, duplicates, missing values, ranges, referential integrity and distributions.'],
        ['4. Cleaning', '04-data-cleaning.ipynb', 'flattened-data.csv', 'cleaned-data.csv',
         'Applies one fix and one label, and re-checks the rest as assertions.'],
        ['5. Enrichment', '05-data-enrichment.ipynb', 'cleaned-data.csv + OWID', 'enriched-data.csv',
         'Adds 7 indicators (each with its year), giving 103 columns.'],
        ['6. Visualization', '06-data-visualization.ipynb', 'enriched-data.csv', 'reports/figures/*.png',
         'Answers 7 questions with charts and supporting statistics.'],
        ['7. Features', '07-feature-engineering.ipynb', 'enriched-data.csv', 'engineered-data.csv',
         'Adds 13 new features, giving 116 columns.'],
        ['8. Model', '08-happiness-model.ipynb', 'engineered-data.csv', 'happiness-model.json',
         'Compares 5 models that predict the happiness score.'],
    ], [0.125, 0.255, 0.19, 0.2, 0.23]),
    Spacer(1, 4),
    p(f'All files are read with the same options: {code("keep_default_na=False")} (otherwise Namibia\'s '
      f'ISO code {code("NA")} would become a missing value), {code("na_values=[\'\']")}, and ISO codes kept '
      f'as strings so that {code("ccn3")} keeps its leading zeros.', 'small'),
]

# ---------------------------------------------------------------- 3. profiling
flat = load_data(ROOT / 'data' / 'flattened-data.csv')
n_rows, n_cols = flat.shape
dtype_counts = flat.dtypes.astype(str).replace({'str': 'object (text / lists)', 'object': 'object (text / lists)',
                                                'string': 'string (ISO codes)'}).value_counts()
dup_rows = [['Identifier', 'Non-null values', 'Duplicates']]
for col in ['uuid', 'common_name', 'official_name', 'alpha_2', 'alpha_3', 'ccn3']:
    dup_rows.append([code(col), str(flat[col].notna().sum()), str(flat[col].dropna().duplicated().sum())])

totals = without_uk_parts(flat)  # the UK already includes its 4 constituent countries
num = totals[['population', 'area_km']]
desc = num.describe(percentiles=[0.05, 0.25, 0.5, 0.75, 0.95]).T
desc['skew'] = num.skew()
fmt = lambda v: f'{v:,.0f}' if abs(v) >= 100 else f'{v:,.2f}'
stats_rows = [['Column', 'Min', '5%', '25%', 'Median', 'Mean', '75%', '95%', 'Max', 'Skew']]
for col, r in desc.iterrows():
    stats_rows.append([code(col)] + [fmt(r[k]) for k in ['min', '5%', '25%', '50%', 'mean', '75%', '95%', 'max']]
                      + [f'{r["skew"]:.2f}'])


def extremes(frame, how, col):
    rows = getattr(frame, how)(5, col)
    return ', '.join(f'{n} ({v:,.0f})' if col == 'population' else f'{n} ({v:,.2f} km²)' if v < 100
                     else f'{n} ({v:,.0f} km²)' for n, v in zip(rows['common_name'], rows[col]))


region = totals.groupby('region').agg(entities=('common_name', 'count'), sovereign=('sovereign', 'sum'),
                                    total_pop=('population', 'sum'), median_pop=('population', 'median'),
                                    total_area=('area_km', 'sum'), median_area=('area_km', 'median'))
region = region.sort_values('entities', ascending=False)
region['share'] = region['total_pop'] / region['total_pop'].sum() * 100
region_rows = [['Region', 'Entities', 'Sovereign', 'Total population', 'Share', 'Median population',
                'Median area (km²)']]
for name, r in region.iterrows():
    region_rows.append([name, str(int(r['entities'])), str(int(r['sovereign'])), f'{r["total_pop"]:,.0f}',
                        f'{r["share"]:.1f}%', f'{r["median_pop"]:,.0f}', f'{r["median_area"]:,.0f}'])
subregions = totals['subregion'].value_counts()
subregion_text = ', '.join(f'{k} {v}' for k, v in subregions.items())

story += [
    PageBreak(),
    p('3. Data profiling findings', 'h1'),
    p(f'Profiling ({code("03-data-profiling.ipynb")}) examined every column of the flattened file before any '
      f'change was made. The file has <b>{n_rows} rows and {n_cols} columns</b>; one row is one country or '
      'territory. The goal was to find out whether the data needs cleaning, and to understand its structure '
      'well enough to analyse it correctly later.'),

    p('3.1 Data types', 'h2'),
    p('The columns fall into five types. Most are text or nested lists kept as text (names, capitals, '
      'currencies, languages, links). The 19 boolean columns are flags: landlocked, sovereign, dependency, '
      'disputed, UN member and observer, and 14 memberships of international organisations.'),
    table([['Type', 'Columns', 'Examples']] + [
        [t, str(c), {'object (text / lists)': 'common_name, region, borders, currencies, languages',
                     'bool': 'landlocked, sovereign, un_member, eu, nato, g20',
                     'float64': 'lat, long, area_km, primary_capital_lat, primary_capital_lng',
                     'string (ISO codes)': 'alpha_2, alpha_3, ccn3 (kept as text for leading zeros)',
                     'int64': 'population'}.get(t, '')] for t, c in dtype_counts.items()],
        [0.25, 0.12, 0.63]),

    p('3.2 Duplicates', 'h2'),
    p('Every identifier is unique. ISO codes have fewer than 258 values because some entities have no code '
      '(see 3.4), not because of duplicates.'),
    table(dup_rows, [0.4, 0.3, 0.3]),

    p('3.3 Missing values', 'h2'),
    p(f'<b>38 of {n_cols} columns</b> have at least one missing value. The chart groups them by size: six '
      'columns are missing in a third or more of the rows, seven in 5-25 %, and the remaining 25 in 9 rows '
      'or fewer.'),
    *figure('profiling-missing-values.png', 'Figure P1. Share of rows missing per column (only columns with '
            'gaps).', max_height=14 * cm),
    p('Almost every gap describes something true about the world rather than an error:'),
    table([
        ['Columns', 'Missing', 'Why'],
        ['dependency_type, parent_alpha2/3', '201 / 199', 'Only the 57 dependencies have a type and a parent '
         'country. Antarctica and Western Sahara are dependencies without a parent, which explains 201 vs 199.'],
        ['alternate_names', '92', 'Optional metadata; not every entity has an alternate name.'],
        ['borders', '89', 'Islands and island nations have no land neighbours (Australia, Japan, Bahamas).'],
        ['gini_coefficient', '87', 'Income inequality was never surveyed for many territories and micro-states.'],
        ['fips, gec, official_link', '61 / 61 / 58', 'Codes assigned by the US government, and official websites, do '
         'not exist for every territory.'],
        ['cioc, fifa', '52 / 48', 'Only entities with an Olympic committee or a FIFA team have these codes.'],
        ['car_signs', '17', 'Mostly territories; a few are source omissions (North Korea, South Sudan).'],
        ['government_type', '16', '15 territories or uninhabited islands governed by a parent country, and '
         'Ireland (a source omission).'],
        ['capitals, primary_capital (+ lat/lng)', '5', 'Antarctica, Bouvet Island, Heard Island, US Minor '
         'Outlying Islands and Macau have no capital city of their own.'],
        ['subregion', '5', 'All 5 are in the Antarctic region, which has no subregions.'],
        ['ccn3, tlds', '9 / 5', 'The 4 unrecognised states and Kosovo have no numeric code or domain. The 4 constituent countries of the UK have '
         'no numeric code.'],
        ['alpha_2, alpha_3', '8', 'Abkhazia, Northern Cyprus, Somaliland, South Ossetia and the 4 constituent countries of the UK have no '
         'ISO 3166-1 codes of their own.'],
        ['flag emoji (3 columns), map links', '5 / 4', 'Not available for the 4 unrecognised states. Northern Ireland has no '
         'flag emoji either.'],
        ['flag_adopted', '9', 'The source gives no adoption date for these flags.'],
        ['currencies (4 columns)', '3', 'Uninhabited: Antarctica, Bouvet Island, Heard Island.'],
        ['languages, native_names, demonym', '1', 'No native population (Antarctica; Bouvet Island for demonym).'],
    ], [0.3, 0.12, 0.58]),

    p('3.4 Entities without ISO codes', 'h2'),
    p(f'ISO status is "official" for 249 rows. Eight rows are "unassigned" and have no '
      'alpha-2, alpha-3 or ccn3 code: the partially recognised Abkhazia, Northern Cyprus, Somaliland and South '
      'Ossetia, and the 4 constituent countries of the UK. Kosovo is "user_assigned" with the codes XK / UNK and no ccn3. This matters for joins: these '
      'rows cannot be matched to other datasets by ISO code, which is why enrichment maps two of them by hand.'),

    p('3.5 Entity taxonomy', 'h2'),
    table([
        ['Group', 'Count', 'Members'],
        ['UN members', '193', 'All sovereign'],
        ['UN observers', '2', 'Palestine, Vatican City'],
        ['Disputed / partially recognised', '6', 'Abkhazia, Kosovo, Northern Cyprus, Somaliland, South Ossetia, '
         'Taiwan'],
        ['Dependencies and territories', '57', 'Not sovereign; 14 dependency types, most often overseas '
         'territory (15) and constituent country (7, including the 4 of the UK)'],
        ['Total', '258', '201 sovereign + 57 non-sovereign'],
    ], [0.32, 0.1, 0.58]),

    p('3.6 Validity and consistency checks', 'h2'),
    table([
        ['Check', 'Rule', 'Result'],
        ['Population', '≥ 0', 'Passed. Only Bouvet Island and Heard Island have 0 (both uninhabited).'],
        ['Area', '> 0', 'Passed. Smallest is Vatican City at 0.44 km².'],
        ['Latitude', '-90 to 90', f'Passed. Range {flat["lat"].min():.1f} to {flat["lat"].max():.1f}.'],
        ['Longitude', '-180 to 180', f'Passed. Range {flat["long"].min():.1f} to {flat["long"].max():.1f}.'],
        ['ccn3 format', 'exactly 3 digits', 'Passed for all 249 values (leading zeros kept).'],
        ['Borders', 'every code exists in alpha_3', 'Passed. All 165 referenced codes resolve; no orphans.'],
        ['Region values', 'known set', 'Passed. 6 regions: Africa, Americas, Antarctic, Asia, Europe, Oceania.'],
    ], [0.18, 0.27, 0.55]),

    p('3.7 Distributions, skew and outliers', 'h2'),
    p('Population and area are the two main numeric columns. Both are extremely right-skewed: a few very '
      'large countries pull the mean far above the median.'),
    p('<b>The constituent countries of the UK.</b> Since 2 January 2027 the API also lists England, Scotland, Wales and Northern '
      'Ireland next to the United Kingdom, which already includes them. They stay in the data, so they can be looked up '
      'in the dashboard, but the statistics and charts from here on use the other <b>254 rows</b>, so that the UK is not '
      'counted twice.'),
    table(stats_rows, [0.13, 0.05, 0.07, 0.09, 0.1, 0.11, 0.11, 0.13, 0.14, 0.07]),
    Spacer(1, 6),
    *figure('profiling-distributions.png', 'Figure P2. Population and area on a log10 scale, with mean and '
            'median.', max_height=6.5 * cm),
    p('On a log scale both look close to a bell shape, so all later analysis uses log scales and medians '
      'rather than raw means. The extremes are real values, not errors, so no outliers were removed:'),
    bullets([
        f'<b>Most populous:</b> {extremes(totals, "nlargest", "population")}.',
        f'<b>Least populous:</b> {extremes(totals, "nsmallest", "population")}.',
        f'<b>Largest area:</b> {extremes(totals, "nlargest", "area_km")}.',
        f'<b>Smallest area:</b> {extremes(totals, "nsmallest", "area_km")}.',
    ]),

    p('3.8 Regions and subregions', 'h2'),
    table(region_rows, [0.13, 0.1, 0.11, 0.2, 0.1, 0.18, 0.18]),
    Spacer(1, 6),
    *figure('profiling-regions.png', 'Figure P3. Entities per region (sovereign vs non-sovereign) and share of '
            'total population.', max_height=6.5 * cm),
    p('Africa has the most entities, but Asia holds 58.8 % of all people. The Americas and Oceania have many '
      'non-sovereign islands, which is why their median population and area are so small. There are '
      f'{subregions.size} subregions after cleaning: {subregion_text}.', 'body'),

    p('3.9 Categorical attributes', 'h2'),
    *figure('profiling-categoricals.png', 'Figure P4. Driving side, measurement system, temperature scale and '
            'first day of the week.', max_height=5 * cm),
    p('Each attribute has one dominant value: 179 entities drive on the right, 246 use the metric system, 241 '
      'use Celsius and 232 start the week on Monday. None of these columns has missing values.'),

    p('3.10 International memberships', 'h2'),
    *figure('profiling-memberships.png', 'Figure P5. Number of entities in each organisation.',
            max_height=6.3 * cm),
    p('The flags follow how the source counts territories. The EU flag is set for 32 rows: the 27 member states '
      'plus 5 French overseas departments that are legally part of the EU (French Guiana, Guadeloupe, '
      'Martinique, Mayotte, Réunion). Schengen has 34 rows, including the non-EU members Iceland, '
      'Liechtenstein, Norway and Switzerland. The G20 flag covers the 19 member countries (the EU and the '
      'African Union are G20 members too, but are not countries). Analysis that counts members must keep '
      'this in mind.'),

    p('3.11 Profiling conclusion', 'h2'),
    p('The data has no duplicates, no invalid ranges and no broken references. Its missing values are '
      'structural and explainable. The only gap that can be fixed without inventing facts is the 5 missing '
      'Antarctic subregions.'),
]

# ---------------------------------------------------------------- 4. cleaning
story += [
    p('4. Data cleaning decisions', 'h1'),
    p('Profiling showed the data is already clean, so cleaning is deliberately minimal.'),
    bullets([
        '<b>One fix:</b> the 5 missing subregions are filled with "Antarctic". The notebook first asserts that '
        'every missing subregion is in the Antarctic region, so a future gap elsewhere would fail loudly '
        'instead of being mislabelled.',
        '<b>One label:</b> the country that the source lists as Israel is named "Israel (Occupied Palestine)". '
        'This is our choice of label, not a correction of the source. Only the display name changes; the '
        'official name, the codes and all values stay as reported.',
        '<b>All other missing values are kept as NaN on purpose.</b> In almost every case the value is '
        'missing because the real-world thing does not exist: sovereign states have no parent country, '
        'islands have no borders, uninhabited places have no capital, currency, language or demonym, and '
        'unrecognised states have no ISO code. Filling these would mean inventing facts.',
        '<b>Source omissions are not patched either</b> (Ireland\'s government type, the car signs of North '
        'Korea and South Sudan). Filling them from other websites was tried and then reverted, because it '
        'mixed sources and added values that are not in the dataset. NaN correctly means "unknown".',
        '<b>Checks as assertions.</b> Shape stays 258 x 89, identifiers stay unique, ranges stay valid, all '
        'border codes still resolve, and the region set is unchanged. After cleaning, 37 columns still have '
        'documented, intentional gaps.',
    ]),
]

# ---------------------------------------------------------------- 5. enrichment
coverage_rows = [['Indicator (column)', 'Original source', 'All 258', f'Sovereign ({n_sov})',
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
    p(f'{code("05-data-enrichment.ipynb")} adds <b>7 indicators</b> from Our World in Data. OWID was chosen over '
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
    KeepTogether([p('Coverage of each new indicator', 'question'),
                  table(coverage_rows, [0.25, 0.27, 0.13, 0.13, 0.11, 0.11])]),
    Spacer(1, 4),
    p('Gaps are kept as NaN and are not random: they are concentrated in territories (17 of 57 have no '
      'indicator at all), uninhabited places, partially recognised states, small island states and countries '
      'in conflict or isolation (for example GDP is missing for Cuba, Eritrea, North Korea, South Sudan, '
      'Venezuela and Yemen). Values older than 2020 remain for 20 internet and 10 happiness entries, and their '
      'year columns make them visible.', 'small'),
]

# ---------------------------------------------------------------- 6. findings
story += [PageBreak(), p('6. Analytical findings', 'h1'),
          p(f'All charts come from {code("06-data-visualization.ipynb")}. Each region keeps the same color and marker '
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
     'Arab world plus Israel (Occupied Palestine), and the United States, Canada and Brazil in the Americas (also Nepal, '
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

# ---------------------------------------------------------------- 7. features
story += [
    p('7. Feature engineering', 'h1'),
    p(f'{code("07-feature-engineering.ipynb")} adds <b>13 new features</b>. They are all calculated from columns '
      'we already had, so they bring in no new source.'),
    table([
        ['Feature', 'What it is', 'Why we added it'],
        [code('population_density'), 'People per km²',
         'Population and area alone do not show how crowded a place is. The median is 87, but Macau has 22,933.'],
        [f'{code("num_languages")}, {code("num_borders")}, {code("num_currencies")}, {code("num_timezones")}, '
         f'{code("num_capitals")}', 'How many of each a country has',
         'The originals are lists stored as text. As numbers, they can be compared, plotted and used in a model.'],
        [f'{code("&lt;metric&gt;_subregion_z")}, {code("&lt;metric&gt;_subregion_rank")}',
         'HDI, happiness and life expectancy compared with the subregion: distance from its average, and rank '
         '(6 features)',
         'Shows who stands out among their neighbours. Cabo Verde has a middling HDI (0.703), but the highest in '
         'Western Africa.'],
        [code('development_index'), 'Average z-score of HDI, life expectancy and internet use',
         'The three rise together (r = 0.79 to 0.90), so one number can sum them up. It runs from -2.37 (South '
         'Sudan) to 1.35 (Hong Kong).'],
    ], [0.31, 0.29, 0.40]),
    Spacer(1, 4),
    p('Density and the counts exist for all 258 rows. The other features are missing wherever the original '
      'indicator is missing. In small subregions the z-scores say little: Australia and New Zealand, for example, '
      'are the only two with data in theirs.', 'small'),
]

# ---------------------------------------------------------------- 8. model
model = json.loads((ROOT / 'data' / 'happiness-model.json').read_text())
model_rows = [['Model', 'R²', 'Average error', 'RMSE']]
for m in model['models']:
    b = (lambda text: f'<b>{text}</b>') if m['model'] == model['winner'] else str
    model_rows.append([b(m['model']), b(f'{m["R²"]:.3f}'), b(f'{m["average error"]:.3f}'), b(f'{m["RMSE"]:.3f}')])
n_model = len(model['predictions'])

story += [
    p('8. Happiness model', 'h1'),
    p(f'{code("08-happiness-model.ipynb")} predicts a country\'s happiness score (0 to 10) from seven features: '
      'GDP per person, life expectancy, internet users, urban population, population density, number of languages '
      'and number of borders. GDP and density are on a log scale. HDI, the development index and the happiness '
      'subregion features are left out, because they are built from the other inputs or from the score itself.'),
    p(f'We compared five models on the <b>{n_model} countries</b> with complete data, using <b>leave-one-out</b>: '
      'each country is predicted by a model trained on all the others, so no model has seen the answer.'),
    table(model_rows, [0.46, 0.18, 0.18, 0.18]),
    Spacer(1, 4),
    p('R² is the share of the differences between countries that the model explains. The average error and RMSE are '
      'in points of happiness, and RMSE counts big misses more.', 'small'),
    p('<b>The winner is linear regression with all seven features.</b> It explains about 66 % of the differences '
      'and is off by 0.53 points on average, against 1.00 for always guessing the average. GDP alone already '
      'explains 64 %, so the other features add only a little.'),
    KeepTogether([
        *figure('model-coefficients.png', 'Figure 8. Points added to the score when a feature rises by one standard '
                'deviation.', max_height=6 * cm),
        p('GDP per person has the greatest positive coefficient (+0.56), then internet use (+0.27) and life '
          'expectancy (+0.16). The greatest negative ones are population density (-0.15) and number of languages '
          '(-0.10). GDP, internet use and life expectancy rise together, so the model cannot fully separate their '
          'effects. The coefficients show what goes together with happiness, not what causes it. The dashboard has '
          'a page for this model, with sliders that update the predicted score live.'),
    ]),
]

# ---------------------------------------------------------------- 9. ethics
OLD_BEFORE = 2020  # same rule as the "Old Data" badge in the dashboard
gini_year = df['gini_coefficient'].dropna().map(lambda text: max(int(year) for year in ast.literal_eval(text)))
old_gini = int((gini_year < OLD_BEFORE).sum())
old_internet = int((df['internet_users_pct_year'] < OLD_BEFORE).sum())
old_happiness = int((df['happiness_score_year'] < OLD_BEFORE).sum())

story += [
    p('9. Data ethics: old data', 'h1'),
    p('Our data shows one number per country, but those numbers do not all describe the same moment. For '
      f'inequality (Gini), <b>{old_gini} of {len(gini_year)}</b> values are from before {OLD_BEFORE}, and the '
      f'oldest, for Trinidad and Tobago, is from {gini_year.min()}. Another {old_internet} internet '
      f'and {old_happiness} happiness values are also from before {OLD_BEFORE}. This is an ethical problem and not only a technical one, because the '
      'gaps are not random: surveys are often missing where there is war, little funding or limited access. '
      'Sudan\'s happiness score, for example, is from 2017, before the war that began in 2023, so showing it as '
      'current would hide what people there are living through. Comparing it with a 2025 score from another country '
      'is also unfair to both. We could not fix the missing surveys, so we chose to be open about them: we store '
      'the year of every indicator, we drop values more than 10 years older than the newest one for the seven '
      f'indicators we added, and the dashboard marks anything from before {OLD_BEFORE} with an "Old Data" badge. '
      'The model still learns from a few old scores, so its predictions for those countries deserve extra '
      'caution.'),
]

# ---------------------------------------------------------------- 10. conclusion
story += [
    p('10. Conclusion', 'h1'),
    p('The pipeline turns a nested API response into a clean, documented, enriched table of 258 entities and '
      '103 columns, with every decision either asserted in code or explained. Profiling showed that the data '
      'needed only one fix; the more important work was deciding not to invent values and recording why each '
      'gap exists. The analysis shows that income is the strongest common thread: it tracks life expectancy '
      '(r = 0.85), happiness (r = 0.81) and internet use (r = 0.86), while population density does not explain '
      'internet access at all (r = 0.14). Size and population are strongly linked, and being landlocked goes '
      'with lower income, most clearly in Africa. The 13 new features and the happiness model point the same way: '
      'a linear model explains about 66 % of the differences in happiness, and GDP alone explains 64 %. All of '
      'these are correlations between countries, not proof of cause.'),
]

# ---------------------------------------------------------------- 11. AI disclosure
story += [
    p('11. AI usage disclosure', 'h1'),
    p('All AI-assisted work in this project was done with <b>Claude</b> inside a <b>Claude '
      'Project</b>. This includes help with writing and reviewing the notebook code and documentation, '
      'building the dashboard and the model, exporting the charts and drafting this report. All numbers in the report come from the notebook '
      'outputs. Conversations in a Claude Project cannot be shared through a publicly accessible link, so '
      'the transcripts are not included in the repository.'),
]

doc = ReportDoc(str(OUT), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                topMargin=1.8 * cm, bottomMargin=1.8 * cm,
                title='Countries of the World: Final Report', author='Data Engineering Project')
frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id='normal')
doc.addPageTemplates([
    PageTemplate(id='cover', frames=[frame], onPage=on_cover),
    PageTemplate(id='content', frames=[frame], onPage=on_page),
])
doc.multiBuild(story, onLaterPages=on_page)  # the bar and page number on every page after the cover
print('Saved', OUT)

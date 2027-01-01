# Countries of the World: Data Engineering Project

Data Engineering course project (14260). A pipeline that downloads data on 254 countries and territories from the [REST Countries API](https://restcountries.com), flattens, profiles and cleans it, enriches it with indicators from [Our World in Data](https://ourworldindata.org), and answers 7 questions with charts.

The final report is **[report.pdf](report.pdf)**.

## Repository structure

```
notebooks/          one notebook per pipeline step (run in the order below)
data/raw/           raw API download, OWID snapshots, Natural Earth map shapes
data/*.csv          output of each step (flattened, cleaned, enriched, engineered)
reports/figures/    chart images used in the report
dashboard/          interactive dashboard (Dash + Plotly)
utilities.py        load_data(), the shared CSV loader used by every notebook and script
reports/*.py        scripts that make the profiling charts and build report.pdf
report.pdf          final report
```

## Pipeline

| # | Notebook | Input | Output |
|---|---|---|---|
| 1 | `01-data-extraction.ipynb` | REST Countries API | `data/raw/countries.json` |
| 2 | `02-data-flattening.ipynb` | `countries.json` | `data/flattened-data.csv` |
| 3 | `03-data-profiling.ipynb` | `flattened-data.csv` | findings only |
| 4 | `04-data-cleaning.ipynb` | `flattened-data.csv` | `data/cleaned-data.csv` |
| 5 | `05-data-enrichment.ipynb` | `cleaned-data.csv` + OWID | `data/enriched-data.csv` |
| 6 | `06-data-visualization.ipynb` | `enriched-data.csv` | `reports/figures/q*.png` |
| 7 | `07-feature-engineering.ipynb` | `enriched-data.csv` | `data/engineered-data.csv` |
| 8 | `08-happiness-model.ipynb` | `engineered-data.csv` | model comparison and coefficients |

## How to run

```bash
pip install -r requirements.txt
cp .env.example .env        # then put your REST Countries API key in .env
jupyter notebook            # run the notebooks in notebooks/ in the order above
```

Only step 1 needs the API key. The raw data is already in `data/raw/`, so steps 2-8 run offline. The enrichment notebook uses the saved OWID snapshot unless you set `REFRESH = True`.

To start the dashboard, run this from the repository root and open http://127.0.0.1:8050:

```bash
python -m dashboard.app
```

To rebuild the report after re-running the notebooks:

```bash
python reports/make_profiling_figures.py
python reports/build_report.py
```

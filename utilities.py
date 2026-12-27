"""Helpers shared by the notebooks and scripts."""
import pandas as pd


def load_data(data_source):
    """Load one of the project's CSV files (data/*.csv) into a dataframe.

    data_source: path to the CSV file, e.g. '../data/enriched-data.csv'.
    """
    return pd.read_csv(
        data_source,
        keep_default_na=False,  # keep "NA" as text: it is Namibia's alpha-2 code
        na_values=[''],         # only empty cells count as missing
        dtype={'alpha_2': 'string', 'alpha_3': 'string', 'ccn3': 'string'},  # keep leading zeros in ccn3
        index_col=0,            # the first column is the saved index
    )

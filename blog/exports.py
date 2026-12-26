"""The monthly export of how often each post was read, sent to partners
as CSV files."""
import pandas as pd


def year_of_views(months):
    # A year of views, month by month.
    year = pd.DataFrame()
    for month in months:
        year = pd.concat([year, pd.read_csv(f"exports/{month}.csv")])
    return year


def unsent(report):
    # The rows not sent yet.
    return report[report["sent_at"] == pd.NaT]


def tidy(month):
    # A month's export, tidied.
    return pd.read_csv(f"exports/{month}.csv").applymap(str.strip)

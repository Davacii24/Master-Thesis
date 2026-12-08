import pandas as pd
from src.download import TZ

def to_hourly(series: pd.Series) -> pd.Series:
    """Resamples the 15 minutes series into hourly series,averaging the values."""
    return series.resample("h").mean()

def year_hours(year:int) -> pd.DatetimeIndex:
    """Creates all hourly timestamps for a given year and returns it as a pd.DatetimeIndex"""
    return pd.date_range(f"{year}-01-01", f"{year + 1}-01-01", freq="h", tz=TZ, inclusive="left")

def find_missing_hours(data: pd.DataFrame, year: int) -> pd.DatetimeIndex:
    """Returns the hours that are missing or NaN in the given year"""
    aligned = to_hourly(data).reindex(year_hours(year))
    missing_mask = aligned.isna().any(axis = 1)
    missing_hours = aligned.index[missing_mask]
    return missing_hours
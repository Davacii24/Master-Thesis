import pandas as pd

def to_hourly(series: pd.Series) -> pd.Series:
    """Resamples the 15 minutes series into hourly series,averaging the values."""
    return series.resample("h").mean()


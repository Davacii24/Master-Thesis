import pandas as pd
from src.download import RAW_DIR, TZ
from src.clean import to_hourly

df = pd.read_parquet(RAW_DIR/"wind_solar_DE_2015.parquet")
print(df.head())
print(len(df))

hourly = to_hourly(df)
print(df.head())
print(len(df))

expected = pd.date_range(start="2016-01-01", end="2017-01-01", freq="h", tz = TZ , inclusive= "left")
print(len(expected))

aligned = df.reindex(expected)
print(aligned.isna())
print(aligned.isna().any(axis=1).sum())

missing_mask = aligned.isna().any(axis=1)
print(aligned[missing_mask])



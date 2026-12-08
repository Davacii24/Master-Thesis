from src.clean import find_missing_hours
from src.download import RAW_DIR, TZ
import pandas as pd

df_1 = pd.read_parquet(RAW_DIR / "load_CZ_2017.parquet")
df_2 = pd.read_parquet(RAW_DIR / "wind_solar_CZ_2015.parquet")
df_3 = pd.read_parquet(RAW_DIR / "load_CZ_2024.parquet")

print(find_missing_hours(df_1, 2017))
print(len(find_missing_hours(df_1, 2017)))

print(find_missing_hours(df_2, 2015))
print(len(find_missing_hours(df_2, 2015)))


print(find_missing_hours(df_3, 2024))
print(len(find_missing_hours(df_3, 2024)))

gaps = df_3.index.to_series().diff()
is_15min = gaps == pd.Timedelta("15min")
quarter_gaps = gaps[is_15min]
print(quarter_gaps.index[0])

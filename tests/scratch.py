import pandas as pd
from src.download import RAW_DIR, TZ
from src.clean import to_hourly

df = pd.read_parquet(RAW_DIR/"wind_solar_DE_2015.parquet")
day = df.loc["2015-01-04"]
print(day.isna().sum())     # NaN count per column
print(day.head())

import pandas as pd
from src.download import RAW_DIR

data = pd.read_parquet(RAW_DIR / "wind_solar_CZ_2023.parquet")

test = data.copy()                               # an independent copy, in memory only
test.loc["2023-06-15 12:00", "Solar"] = 0        # plant ONE fake midday zero

values = test["Solar"]
mask = (test.index.hour.isin(range(10, 16))) & (test.index.month.isin(range(4, 10))) & (values == 0)
print(mask.sum())                                # should print 1


from src.clean import build_dataset , ROOT  # check the exact name: build_datasets vs build_dataset
df = build_dataset()
print(df.columns)
print(df.shape)
print(df.head())

TABLES_DIR = ROOT / "results" / "tables"
df.to_csv(TABLES_DIR / "test_final_data_set", index=True)
df.round(2).to_csv(TABLES_DIR / "dataset_preview.csv", sep=";", decimal=",")
df.round(2).to_csv(TABLES_DIR / "dataset_preview.csv")
import matplotlib.pyplot as plt
import pandas as pd
from src.clean import build_dataset

df = build_dataset()

daily = df["price"].resample("D").mean()      # hourly → daily average

daily.plot(figsize=(12, 4), title="Czech day-ahead price, daily average")
plt.ylabel("EUR/MWh")
plt.tight_layout()                            # avoids cut-off labels
plt.show()

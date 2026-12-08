import pandas as pd

idx = pd.date_range("2024-01-01 00:00", periods=3, freq="h")
data = pd.DataFrame(
    {"load": [100, 110, 130], "wind": [5, 6, 8]},
    index=idx[[0, 1]].append(pd.DatetimeIndex(["2024-01-01 03:00"])),
)
print(data)

expected = pd.date_range("2024-01-01 ", "2024-01-01", freq="h", inclusive="left")
print(expected)

aligned = data.reindex(expected)

missing_mask = aligned.isna().any(axis=1)
print(aligned[missing_mask])

print(aligned.isna())
print(aligned.isna().any(axis=1).sum())
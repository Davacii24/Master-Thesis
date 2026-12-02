from src.download import download_prices

assert len(download_prices("CZ", "2024-03-01", "2024-03-02")) == 24
assert len(download_prices("CZ", "2024-03-31", "2024-04-01")) == 23
assert len(download_prices("CZ", "2024-03-01", "2024-04-01")) == 743
print("Step 1.6 passed!")
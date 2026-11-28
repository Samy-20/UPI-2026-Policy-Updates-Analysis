import pandas as pd
import os

RAW_PATH = "../data/raw/upi_transactions_2024.csv"
OUT_PATH = "../data/Processed/clean_transactions.csv"

AMOUNT_COL = None
DATE_COL = "timestamp"


def find_col(df, keywords):
    for c in df.columns:
        if any(k in c.lower() for k in keywords):
            return c
    return None


def main():

  #load
  df = pd.read_csv(RAW_PATH)
  print(f"loads: {df.shape[0]} rows, {df.shape[1]} columns")

  #columns filtering
  df.columns = df.columns.str.strip().str.lower().str.replace(r"[^a-z0-9]+", "_", regex=True)
  # print(df.columns)

  amount_col = (AMOUNT_COL or find_col(df, ["amount", "value"]))
  date_col = (DATE_COL or find_col(df, ["timestamp", "datetime"]))

  print(date_col)

  # remove duplicates
  before = len(df)
  df = df.drop_duplicates()
  print(f"{before}, {len(df)}")

  # strip sapce from column text
  for c in df.select_dtypes(include = "object").columns:
    df[c] = df[c].astype(str).str.strip()

  # convert the data types
  if amount_col:
    df[amount_col] = pd.to_numeric(df[amount_col], errors = "coerce")
  
  if date_col:
      df[date_col] = pd.to_datetime(df[date_col], errors="coerce")

      df["month"] = df[date_col].dt.month_name()
      df["hour"] = df[date_col].dt.hour

  print("Missing values per column:\n", df.isna().sum())

  if amount_col:
      bins = [0, 2000, 50000, float("inf")]
      labels = ["Up to 2,000", "2,000 to 50,000", "50,000 and above"]
      df["amount_band"] = pd.cut(df[amount_col], bins=bins, labels=labels, right=True)
      print("\nShare of transactions by amount band (%):")
      print((df["amount_band"].value_counts(normalize=True) * 100).round(2))

  df.to_csv(OUT_PATH, index=False)
  print(f"\nSaved {len(df)} clean rows to {OUT_PATH}")


main()
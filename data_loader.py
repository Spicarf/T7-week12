# Nama  : [Nama Mahasiswa]
# NIM   : [NIM Mahasiswa]
# Kelas : [Kelas]

import pandas as pd


def load_data(filepath: str) -> pd.DataFrame:
    df = pd.read_csv(filepath, encoding="latin-1")
    df.columns = df.columns.str.strip()

    for col in ("Order Date", "Ship Date"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], dayfirst=True, errors="coerce")

    if "Order Date" in df.columns:
        df["Month"]   = df["Order Date"].dt.to_period("M").astype(str)
        df["Quarter"] = df["Order Date"].dt.to_period("Q").astype(str)
        df["Year"]    = df["Order Date"].dt.year.astype("Int64")

    for col in ("Sales", "Profit", "Quantity", "Discount"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    subset = [c for c in ("Sales", "Profit") if c in df.columns]
    df.dropna(subset=subset, inplace=True)
    df.reset_index(drop=True, inplace=True)

    return df


def get_summary(df: pd.DataFrame) -> dict:
    total_sales  = float(df["Sales"].sum())
    total_profit = float(df["Profit"].sum())

    return {
        "total_orders":    df["Order ID"].nunique() if "Order ID" in df.columns else len(df),
        "total_sales":     total_sales,
        "total_profit":    total_profit,
        "total_customers": df["Customer ID"].nunique() if "Customer ID" in df.columns else 0,
        "avg_discount":    float(df["Discount"].mean() * 100) if "Discount" in df.columns else 0.0,
        "profit_margin":   (total_profit / total_sales * 100) if total_sales != 0 else 0.0,
    }
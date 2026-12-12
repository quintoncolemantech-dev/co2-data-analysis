"""Monthly CO2 at Mauna Loa (NOAA): clean, query with SQL, and check with pandas.

Data: NOAA Global Monitoring Laboratory, via github.com/datasets/co2-ppm (public domain).
"""
import pathlib
import sqlite3
import sys

import pandas as pd

DATA = pathlib.Path(__file__).resolve().parents[1] / "data" / "co2-mm-mlo.csv"
SENTINELS = {"Number of Days": -1, "Standard Deviation": -9.99, "Uncertainty": -0.99}


def load(path=DATA) -> pd.DataFrame:
    df = pd.read_csv(path)
    for col, bad in SENTINELS.items():            # placeholders mean "not measured", not a number
        df[col] = df[col].mask(df[col] == bad)
    df["Year"] = df["Date"].str[:4].astype(int)
    return df


def annual_sql(df: pd.DataFrame) -> pd.DataFrame:
    con = sqlite3.connect(":memory:")
    df[["Year", "Average"]].to_sql("co2", con, index=False)
    q = """SELECT Year, AVG(Average) AS mean_ppm, COUNT(*) AS months
           FROM co2 GROUP BY Year HAVING COUNT(*) = 12 ORDER BY Year"""
    return pd.read_sql(q, con)


def annual_pandas(df: pd.DataFrame) -> pd.DataFrame:
    g = df.groupby("Year")["Average"].agg(["mean", "count"])
    g = g[g["count"] == 12]
    return pd.DataFrame({"Year": g.index, "mean_ppm": g["mean"].values, "months": g["count"].values})


def same(a: pd.DataFrame, b: pd.DataFrame) -> bool:
    """Compare before rounding: SQLite and pandas round halves differently."""
    import numpy as np
    return a.Year.equals(b.Year) and a.months.equals(b.months) and bool(np.allclose(a.mean_ppm, b.mean_ppm, atol=1e-9))


def main():
    df = load()
    sql, pdv = annual_sql(df), annual_pandas(df)
    print(f"Rows: {len(df)}  ({df.Date.iloc[0]} to {df.Date.iloc[-1]})")
    print(f"Placeholder values cleaned: {int(sum((pd.read_csv(DATA)[c] == v).sum() for c, v in SENTINELS.items()))}")
    print(f"Full years kept: {len(sql)}  (partial first/last years dropped)")
    print(f"SQL and pandas annual means match: {same(sql, pdv)}")
    first, last = sql.iloc[0], sql.iloc[-1]
    print(f"{int(first.Year)}: {first.mean_ppm:.2f} ppm   {int(last.Year)}: {last.mean_ppm:.2f} ppm   "
          f"change: +{last.mean_ppm - first.mean_ppm:.2f} ppm")
    for decade in (1960, 1990, 2010):
        d = sql[(sql.Year >= decade) & (sql.Year < decade + 10)]
        print(f"  {decade}s average growth: {(d.mean_ppm.iloc[-1] - d.mean_ppm.iloc[0]) / (len(d) - 1):.2f} ppm/year")
    if "--chart" in sys.argv:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(8, 4))
        ax.plot(sql.Year, sql.mean_ppm, color="#1f6feb")
        ax.set(title="Annual mean CO2 at Mauna Loa (full years only)", xlabel="Year", ylabel="CO2 (ppm)")
        ax.grid(alpha=0.3)
        fig.tight_layout(); fig.savefig("co2_annual.png", dpi=120)
        print("Chart saved: co2_annual.png")


if __name__ == "__main__":
    main()

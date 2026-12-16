"""Rebuild the grouped data embedded in index.html from the raw CSV.

Usage (from the repo root):  python scripts/build_3d_data.py

The page only needs grouped counts (country x gender x active x age band x
products), so no customer-level rows are ever published.
Row format: [geo, gender, active, age_band, products-1, customers, churned]
"""
import re
import sys
import pandas as pd

csv_path = sys.argv[1] if len(sys.argv) > 1 else "dataset/Churn_Modelling.csv"
df = pd.read_csv(csv_path)

df["g"] = df.Geography.map({"France": 0, "Germany": 1, "Spain": 2})
df["s"] = df.Gender.map({"Female": 0, "Male": 1})
df["a"] = df.IsActiveMember
df["ab"] = pd.cut(df.Age, [0, 29, 39, 49, 59, 200], labels=False)  # <30, 30s, 40s, 50s, 60+
df["p"] = df.NumOfProducts - 1

cube = df.groupby(["g", "s", "a", "ab", "p"]).Exited.agg(["count", "sum"]).reset_index()
rows = [[int(r.g), int(r.s), int(r.a), int(r.ab), int(r.p), int(r["count"]), int(r["sum"])]
        for _, r in cube.iterrows()]
data = "var R = " + str(rows).replace(" ", "") + ";"

html = open("docs/index.html", encoding="utf-8").read()
html, n = re.subn(r"var R = \[\[.*?\]\];", lambda m: data, html, count=1, flags=re.S)
assert n == 1, "could not find the data array in docs/index.html"
open("docs/index.html", "w", encoding="utf-8").write(html)
print(f"Embedded {len(rows)} groups covering {sum(r[5] for r in rows):,} customers")

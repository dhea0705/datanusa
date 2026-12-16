import json
from pathlib import Path
import pandas as pd

GEO = Path("data/geo/provinsi.geojson")
CSV = Path("data/clean/pangan/harga_provinsi.csv")

with open(GEO, encoding="utf-8") as f:
    geo = json.load(f)

fitur = geo["features"]
nama_peta = {str(f["properties"]["name"]).strip().upper() for f in fitur}
nama_data = {n.strip().upper() for n in pd.read_csv(CSV)["provinsi"].unique()}

print("Jumlah nama di peta:", len(nama_peta), "| di data:", len(nama_data))
print("Cocok:", len(nama_peta & nama_data))
print("Ada di data, tidak ada di peta:", sorted(nama_data - nama_peta))
print("Ada di peta, tidak ada di data:", sorted(nama_peta - nama_data))
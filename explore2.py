from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw/pangan")
files = sorted(RAW_DIR.glob("*.xlsx")) [0]
df = pd.read_excel(files)

# 1. semua nama wilayah
print (df["Komoditas (Rp)"]. tolist())

# 2. Jumlah sel berisi "-" (data kosong)
kolom_tanggal = df.columns[2:]
jumlah_strip = (df[kolom_tanggal] == "-").sum().sum()
print("Jumlah sel '-':", jumlah_strip)

# 3. Cek apakah tanggal hanya hari kerja
tanggal = pd.to_datetime(
    [str(c).replace(" ", "") for c in kolom_tanggal],
    format="%d/%m/%Y",
)
print("Jumlah kolom tanggal:", len(tanggal))
print("Hari yang muncul:", sorted(set(tanggal.day_name())))
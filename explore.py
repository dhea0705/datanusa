from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw/pangan")

files = sorted(RAW_DIR.glob("*.xlsx"))
print("File ditemukan:", [f.name for f in files])

df = pd.read_excel(files[0])

print("Ukuran (baris, kolom):", df.shape)
print(df.head(10))
print(df.dtypes)
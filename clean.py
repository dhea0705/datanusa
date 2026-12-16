from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw/pangan")
CLEAN_DIR = Path("data/clean/pangan")
CLEAN_DIR.mkdir(parents=True, exist_ok=True)

def bersihkan_file(path):
    """Baca satu file mentah PIHPS, kembalikan tabel 'panjang' yang rapi."""
    komoditas = path.stem.split("_")[0]

    df = pd.read_excel(path)
    df = df.drop(columns="No")
    df = df.rename(columns={"Komoditas (Rp)": "provinsi"})

    # Lebar -> panjang
    panjang = df.melt(id_vars="provinsi", var_name="tanggal", value_name="harga")

    # Teks tanggal -> tanggal sungguhan
    teks_tanggal = panjang["tanggal"].astype(str).str.replace(" ", "", regex=False)
    panjang["tanggal"] = pd.to_datetime(teks_tanggal, format="%d/%m/%Y")

    # Teks harga -> angka
    harga = panjang["harga"].astype(str).str.strip()
    harga = harga.mask(harga == "-")
    harga = harga.str.replace(",", "", regex=False)
    panjang["harga"] = pd.to_numeric(harga)

    panjang["komoditas"] = komoditas
    return panjang


files = sorted(RAW_DIR.glob("*.xls*"))
semua = pd.concat([bersihkan_file(f) for f in files], ignore_index=True)

# Pisahkan rata-rata nasional dari data provinsi
nasional = semua[semua["provinsi"] == "Semua Provinsi"]
provinsi = semua[semua["provinsi"] != "Semua Provinsi"]

# Simpan
provinsi.to_csv(CLEAN_DIR / "harga_provinsi.csv", index=False)
nasional.to_csv(CLEAN_DIR / "harga_nasional.csv", index=False)

# Pemeriksaan
print("File diproses:", [f.name for f in files])
print("Provinsi:", provinsi.shape, "| Nasional:", nasional.shape)
print("Jumlah harga kosong:", semua["harga"].isna().sum())
print("Duplikat:", semua.duplicated(["komoditas", "provinsi", "tanggal"]).sum())
print(provinsi.dtypes)
print(provinsi.head())

print()
print(provinsi.groupby("komoditas")["harga"].agg(
    baris="size",
    kosong=lambda s: s.isna().sum(),
    termurah="min",
    termahal="max",
))
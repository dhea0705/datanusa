from pathlib import Path
import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

clean_dir = Path("data/clean/pangan")

provinsi = pd.read_csv(clean_dir / "harga_provinsi.csv", parse_dates=["tanggal"])
nasional = pd.read_csv(clean_dir / "harga_nasional.csv", parse_dates=["tanggal"])

# 1. Ringkasan nasional
nas = nasional.sort_values("tanggal")
awal = nas["harga"].iloc[0]
akhir = nas["harga"].iloc[-1]
persen = (akhir - awal) / awal * 100
print ("=== 1. NASIONAL ===")
print (f"Harga awal : Rp{awal:,.0F} ({nas['tanggal'].iloc[0].date()})")
print (f"Harga akhir: Rp{akhir:,.0F} ({nas['tanggal'].iloc[-1].date()})")
print (f"Perubahan  : {persen:+.2F}%")

#2. Peringkat Provinsi
per_prov = (
    provinsi.sort_values("tanggal")
    .groupby("provinsi")["harga"]
    .agg(awal="first", akhir="last")
)
per_prov["perubahan_persen"] = (per_prov["akhir"] - per_prov["awal"]) / per_prov["awal"] * 100

print("\n=== 2a. 5 PROVINSI TERMAHAL (harga akhir) ===")
print(per_prov.sort_values("akhir", ascending=False).head(5).round(1))
print("\n=== 2b. 5 PROVINSI TERMURAH (harga akhir) ===")
print(per_prov.sort_values("akhir").head(5).round(1))
print("\n=== 2c. 5 PROVINSI KENAIKAN TERTINGGI ===")
print(per_prov.sort_values("perubahan_persen", ascending=False).head(5).round(1))

# 3. Volatilitas (seberapa naik-turun harganya
vol = provinsi.groupby("provinsi")["harga"].agg(rata_rata="mean", simpangan="std")
vol["variasi_persen"] = vol["simpangan"] / vol["rata_rata"] * 100
print("\n=== 3. 5 PROVINSI PALING BERFLUKTUASI ===")
print(vol.sort_values("variasi_persen", ascending=False).head(5).round(2))

# 3b. volatilitas harian (bebas efek tren)
urut = provinsi.sort_values(["provinsi", "tanggal"]).copy()
urut["ubah_harian_persen"] = (
    urut.groupby("provinsi")["harga"].pct_change(fill_method=None) * 100
)
vol_harian = urut.groupby("provinsi")["ubah_harian_persen"].std()
print("\n=== 3b. 5 PROVINSI PALING BERFLUKTUASI HARIAN ===")
print(vol_harian.sort_values(ascending=False).head(5).round(3))

# 4. Rata-rata mingguan nasional
mingguan = nas.set_index("tanggal")["harga"].resample("W").mean()
print("\n=== 4. RATA-RATA MINGGUAN NASIONAL (5 minggu pertama) ===")
print(mingguan.head(5).round(0))

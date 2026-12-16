import pandas as pd

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", None)

df = pd.read_csv("data/clean/pangan/harga_provinsi.csv", parse_dates=["tanggal"])

# 1. Provinsi apa saja yang ada di tiap komoditas
semua = set(df["provinsi"].unique())
print("=== 1. JUMLAH PROVINSI PER KOMODITAS ===")
for nama, g in df.groupby("komoditas"):
    ada = set(g["provinsi"].unique())
    print(f"{nama}: {len(ada)} provinsi | tidak ada: {sorted(semua - ada)}")

# 2. Ringkasan lengkap
print("\n=== 2. RINGKASAN HARGA ===")
print(df.groupby("komoditas")["harga"].agg(
    baris="size",
    kosong=lambda s: s.isna().sum(),
    termurah="min",
    rata_rata="mean",
    termahal="max",
).round(0))

# 3. Harga tertinggi tiap komoditas: provinsi dan tanggalnya
print("\n=== 3. 5 HARGA TERTINGGI PER KOMODITAS ===")
for nama, g in df.groupby("komoditas"):
    print(nama)
    print(g.sort_values("harga", ascending=False).head(5)[["provinsi", "tanggal", "harga"]].to_string(index=False))

# 4. Sel kosong per provinsi
print("\n=== 4. SEL KOSONG PER PROVINSI ===")
kosong = df[df["harga"].isna()].groupby(["komoditas", "provinsi"]).size()
print(kosong if len(kosong) else "tidak ada")
# DataNusa

Dashboard interaktif untuk memantau harga pangan di pasar tradisional Indonesia, dibuat dengan Python dan Streamlit.

Demo: _(isi dengan link Streamlit setelah deploy)_

## Fitur

- **Papan harga:** harga nasional terbaru, perubahannya sejak awal periode, serta provinsi termahal dan termurah.
- **Tren harga:** bandingkan beberapa provinsi dengan harga nasional dalam satu grafik.
- **Peta:** warnai 34 provinsi berdasarkan harga terakhir atau perubahan sejak awal periode.
- **Peringkat provinsi:** urutan harga terakhir dari termurah sampai termahal.
- **Data dan unduhan CSV** untuk periode dan komoditas yang dipilih.

## Sumber data

- Harga: [Pusat Informasi Harga Pangan Strategis (PIHPS) Nasional](https://www.bi.go.id/hargapangan), Bank Indonesia. Harga pasar tradisional, harian.
- Batas wilayah provinsi: repositori GitHub `eppofahmi/geojson-indonesia` (34 provinsi).

Data harga dimiliki oleh sumbernya. Proyek ini hanya menampilkan ulang untuk tujuan belajar.

## Keterbatasan

- Data hanya tersedia pada hari kerja (Senin sampai Jumat) dan belum diperbarui otomatis.
- Tidak semua provinsi punya data untuk setiap komoditas (misalnya Aceh dan Sumatera Barat pada cabai rawit merah). Provinsi tanpa data ditampilkan abu-abu di peta.
- Beberapa hari bisa kosong untuk provinsi tertentu. "Harga terakhir" diambil dari hari terakhir yang ada datanya.
- Peta memakai pembagian 34 provinsi, sesuai data sumber, sehingga belum mencakup provinsi hasil pemekaran Papua.
- Harga nasional adalah angka dari Bank Indonesia, tidak dihitung ulang. Nilai ekstrem ditampilkan apa adanya.

## Menjalankan di komputer sendiri

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows; di Mac/Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Memperbarui atau menambah data

1. Unduh tabel harga dari situs PIHPS: berdasarkan komoditas, pasar tradisional, harian, tingkat provinsi.
2. Simpan di `data/raw/pangan/` dengan nama `komoditas_periode.xlsx`, misalnya `cabai-rawit-merah_2026-09.xlsx`.
   Gunakan tanda strip di dalam nama komoditas dan garis bawah hanya sebagai pemisah dari periode.
3. Jalankan `python clean.py`. Hasilnya ada di `data/clean/pangan/`.

## Struktur proyek

```
datanusa/
├── app.py                  # aplikasi Streamlit
├── clean.py                # membersihkan file mentah PIHPS menjadi CSV rapi
├── requirements.txt
├── .streamlit/config.toml  # tema
└── data/
    ├── clean/pangan/       # harga_provinsi.csv, harga_nasional.csv
    └── geo/provinsi.geojson
```

## Rencana

- Modul gempa bumi dari data terbuka BMKG.
- Pembaruan data pangan secara berkala.
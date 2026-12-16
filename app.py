import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="DataNusa: Harga Pangan", page_icon="🌾", layout="wide")

CLEAN_DIR = Path("data/clean/pangan")
GEO_FILE = Path("data/geo/provinsi.geojson")

# ---------- Palet warna (nama diambil dari dunia pasar) ----------
HIJAU = "#1F4D3A"    # daun pisang
KUNYIT = "#E3A80F"
CABAI = "#C8362B"
TINTA = "#1B2A24"
GARIS = "#D3D9CC"
ABU = "#6B7770"
PALET = ["#1F4D3A", "#C8362B", "#2B6CB0", "#B7791F", "#7B4FA3", "#2F9E8F", "#D1658A", "#5B6B2F"]

# Skala warna peta
SKALA_HARGA = ["#F1F4E8", "#B9CDA0", "#5E8F5A", "#1F4D3A"]   # terang -> gelap
SKALA_UBAH = ["#2F9E6B", "#F6F7F2", "#C8362B"]               # turun - nol - naik

# Nama di peta yang berbeda dari nama di data BI (huruf kapital semua)
KOREKSI_NAMA = {"DI YOGYAKARTA": "DAERAH ISTIMEWA YOGYAKARTA"}

BULAN = [
    "Januari", "Februari", "Maret", "April", "Mei", "Juni",
    "Juli", "Agustus", "September", "Oktober", "November", "Desember",
]


# ---------- Fungsi bantu ----------
def rupiah(angka):
    """16550 -> 'Rp16.550' (titik sebagai pemisah ribuan, gaya Indonesia)."""
    return "Rp" + f"{angka:,.0f}".replace(",", ".")


def tgl_indo(ts):
    """Timestamp 2026-11-27 -> '27 November 2026'."""
    return f"{ts.day} {BULAN[ts.month - 1]} {ts.year}"


def persen_indo(angka):
    """1.2232 -> '1,22' (koma sebagai desimal)."""
    return f"{angka:.2f}".replace(".", ",")


def baris_papan(label, nilai):
    """Satu baris daftar harga: label ......... nilai."""
    return (
        '<div class="baris">'
        f"<span>{label}</span>"
        '<span class="titik"></span>'
        f"<b>{nilai}</b>"
        "</div>"
    )


def rapikan(fig, tinggi):
    """Gaya grafik yang sama untuk semua grafik."""
    fig.update_layout(
        height=tinggi,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Instrument Sans, sans-serif", color=TINTA, size=13),
        margin=dict(l=0, r=0, t=10, b=0),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0, title_text=""),
        separators=",.",  # desimal koma, ribuan titik
    )
    fig.update_xaxes(linecolor=GARIS, title_text="")
    fig.update_yaxes(zeroline=False)
    return fig


# ---------- Gaya halaman (CSS) ----------
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700&family=Instrument+Sans:wght@400;500;600&display=swap');

.stApp { font-family: 'Instrument Sans', sans-serif; }
.block-container { padding-top: 2.2rem; max-width: 1180px; }

.merek {
    font-family: 'Barlow Condensed', sans-serif;
    font-weight: 700; font-size: 2.6rem; line-height: 1;
    color: #1F4D3A; margin: 0;
}
.sub { color: #6B7770; margin: .35rem 0 1.4rem 0; font-size: 1.02rem; }

/* Papan harga */
.papan {
    background: #1F4D3A; color: #F6F7F2;
    border-radius: 6px; padding: 1.6rem 1.8rem;
    display: grid; grid-template-columns: 1.1fr 1fr; gap: 2.2rem;
    margin-bottom: 1.6rem;
    box-shadow: inset 0 0 0 5px #1F4D3A, inset 0 0 0 6px rgba(246,247,242,.28);
}
.papan-label { font-size: .98rem; opacity: .85; }
.papan-angka {
    font-family: 'Barlow Condensed', sans-serif; font-weight: 700;
    font-size: 4.6rem; line-height: 1.05; color: #E3A80F; margin: .15rem 0;
}
.papan-ubah { font-size: 1rem; }
.papan-ubah.naik { color: #FFA79B; }
.papan-ubah.turun { color: #9BE3B4; }
.papan-ubah.datar { color: #F6F7F2; opacity: .85; }
.papan-kanan { align-self: center; }
.baris { display: flex; align-items: baseline; gap: .55rem; padding: .42rem 0; }
.baris .titik {
    flex: 1; border-bottom: 2px dotted rgba(246,247,242,.4);
    transform: translateY(-4px);
}
.baris b { font-family: 'Barlow Condensed', sans-serif; font-size: 1.45rem; font-weight: 600; }

@media (max-width: 760px) {
    .papan { grid-template-columns: 1fr; gap: 1rem; }
    .papan-angka { font-size: 3.6rem; }
}
</style>
""",
    unsafe_allow_html=True,
)


# ---------- Data ----------
@st.cache_data
def muat_data():
    provinsi = pd.read_csv(CLEAN_DIR / "harga_provinsi.csv", parse_dates=["tanggal"])
    nasional = pd.read_csv(CLEAN_DIR / "harga_nasional.csv", parse_dates=["tanggal"])
    return provinsi, nasional


@st.cache_data
def muat_geojson():
    with open(GEO_FILE, encoding="utf-8") as f:
        return json.load(f)


provinsi, nasional = muat_data()

# ---------- Sidebar ----------
st.sidebar.header("Atur tampilan")

komoditas = st.sidebar.selectbox(
    "Komoditas",
    sorted(provinsi["komoditas"].unique()),
    format_func=lambda k: k.replace("-", " ").capitalize(),
)

tgl_min = provinsi["tanggal"].min().date()
tgl_max = provinsi["tanggal"].max().date()
rentang = st.sidebar.date_input(
    "Rentang tanggal",
    value=(tgl_min, tgl_max),
    min_value=tgl_min,
    max_value=tgl_max,
)
if len(rentang) != 2:
    st.info("Pilih tanggal akhir pada kalender di sidebar.")
    st.stop()
mulai, selesai = pd.to_datetime(rentang[0]), pd.to_datetime(rentang[1])

daftar_provinsi = sorted(provinsi["provinsi"].unique())
awalan = [p for p in ["Riau", "Maluku Utara", "DKI Jakarta"] if p in daftar_provinsi]
terpilih = st.sidebar.multiselect("Bandingkan provinsi", daftar_provinsi, default=awalan)

# ---------- Saring data ----------
data = provinsi[
    (provinsi["komoditas"] == komoditas) & (provinsi["tanggal"].between(mulai, selesai))
].dropna(subset=["harga"])

nas = (
    nasional[
        (nasional["komoditas"] == komoditas)
        & (nasional["tanggal"].between(mulai, selesai))
    ]
    .dropna(subset=["harga"])
    .sort_values("tanggal")
)

if nas.empty or data.empty:
    st.warning("Tidak ada data pada rentang tanggal ini. Ubah rentang di sidebar.")
    st.stop()

# ---------- Angka untuk papan harga ----------
awal = nas["harga"].iloc[0]
akhir = nas["harga"].iloc[-1]
tgl_awal = tgl_indo(nas["tanggal"].iloc[0])
tgl_akhir = tgl_indo(nas["tanggal"].iloc[-1])
nama_tampil = komoditas.replace("-", " ")
perubahan = (akhir - awal) / awal * 100

if abs(perubahan) < 0.005:
    kelas, simbol, kata = "datar", "=", "tidak berubah"
elif perubahan > 0:
    kelas, simbol, kata = "naik", "▲", f"naik {persen_indo(perubahan)}%"
else:
    kelas, simbol, kata = "turun", "▼", f"turun {persen_indo(abs(perubahan))}%"

terakhir = data.sort_values("tanggal").groupby("provinsi")["harga"].last().sort_values()
ringkas = data.sort_values("tanggal").groupby("provinsi")["harga"].agg(awal="first", akhir="last")
ringkas["perubahan"] = (ringkas["akhir"] - ringkas["awal"]) / ringkas["awal"] * 100

nama_murah, harga_murah = terakhir.index[0], terakhir.iloc[0]
nama_mahal, harga_mahal = terakhir.index[-1], terakhir.iloc[-1]

# ---------- Kepala halaman ----------
st.markdown(
    '<h1 class="merek">DataNusa</h1>'
    '<p class="sub">Harga pangan di pasar tradisional Indonesia, dari data resmi Bank Indonesia.</p>',
    unsafe_allow_html=True,
)

papan = (
    '<div class="papan">'
    '<div class="papan-kiri">'
    f'<div class="papan-label">Harga {nama_tampil} nasional per {tgl_akhir}</div>'
    f'<div class="papan-angka">{rupiah(akhir)}</div>'
    f'<div class="papan-ubah {kelas}">{simbol} {kata} sejak {tgl_awal}</div>'
    "</div>"
    '<div class="papan-kanan">'
    + baris_papan(f"Termahal, {nama_mahal}", rupiah(harga_mahal))
    + baris_papan(f"Termurah, {nama_murah}", rupiah(harga_murah))
    + baris_papan("Selisih keduanya", rupiah(harga_mahal - harga_murah))
    + "</div></div>"
)
st.markdown(papan, unsafe_allow_html=True)

# ---------- Tiga tab ----------
tab_tren, tab_peta, tab_peringkat, tab_data = st.tabs(
    ["Tren harga", "Peta", "Peringkat provinsi", "Data"]
)

with tab_tren:
    if not terpilih:
        st.info("Pilih minimal satu provinsi di sidebar untuk dibandingkan.")
    else:
        ada_data = set(data["provinsi"])
        tanpa = [p for p in terpilih if p not in ada_data]
        if tanpa:
            st.caption(f"Tidak ada data {nama_tampil} untuk: {', '.join(tanpa)}.")
        tren = data[data["provinsi"].isin(terpilih)]
        gabungan = pd.concat([tren, nas.assign(provinsi="Nasional (BI)")], ignore_index=True)

        fig = px.line(
            gabungan,
            x="tanggal",
            y="harga",
            color="provinsi",
            color_discrete_sequence=PALET,
            labels={"tanggal": "Tanggal", "harga": "Harga (Rp)", "provinsi": "Wilayah"},
        )
        fig.update_traces(line=dict(width=2.2))
        fig.update_traces(
            line=dict(color=ABU, width=3, dash="dot"),
            selector=dict(name="Nasional (BI)"),
        )
        rapikan(fig, 440)
        fig.update_layout(hovermode="x unified")
        fig.update_yaxes(gridcolor=GARIS, tickformat=",.0f", title_text="Harga (Rp)")

        dari_nol = st.checkbox("Mulai sumbu harga dari Rp0")
        if dari_nol:
            fig.update_yaxes(rangemode="tozero")

        st.plotly_chart(fig, config={"displayModeBar": False})
        st.caption(
            "Sumbu harga tidak selalu mulai dari nol, jadi perubahan kecil bisa tampak besar. "
            "Centang kotak di atas untuk melihat skala yang sebenarnya."
        )

with tab_peta:
    if not GEO_FILE.exists():
        st.warning(f"File peta belum ada: {GEO_FILE}")
    else:
        geo = muat_geojson()
        mode = st.radio(
            "Warnai peta berdasarkan",
            ["Harga terakhir", "Perubahan sejak awal periode"],
            horizontal=True,
        )

        peta = ringkas.reset_index()
        peta["kunci"] = peta["provinsi"].str.upper().replace(KOREKSI_NAMA)

        if mode == "Harga terakhir":
            kolom, skala, tengah, judul, format_skala = (
                "akhir", SKALA_HARGA, None, "Harga (Rp)", ",.0f",
            )
        else:
            kolom, skala, tengah, judul, format_skala = (
                "perubahan", SKALA_UBAH, 0, "Perubahan (%)", ".1f",
            )

        fig3 = px.choropleth(
            peta,
            geojson=geo,
            locations="kunci",
            featureidkey="properties.name",
            color=kolom,
            color_continuous_scale=skala,
            color_continuous_midpoint=tengah,
            hover_name="provinsi",
            hover_data={"kunci": False, "awal": ":,.0f", "akhir": ":,.0f", "perubahan": ":.2f"},
            labels={"awal": "Harga awal", "akhir": "Harga akhir", "perubahan": "Perubahan (%)"},
        )
        fig3.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
        fig3.update_traces(marker_line_color="#F6F7F2", marker_line_width=0.6)

        # Lapisan dasar abu-abu: provinsi tanpa data tetap tergambar (tidak berlubang)
        nama_di_peta = [f["properties"]["name"] for f in geo["features"]]
        dasar = go.Choropleth(
            geojson=geo,
            locations=nama_di_peta,
            featureidkey="properties.name",
            z=[0] * len(nama_di_peta),
            colorscale=[[0, "#DCE0D5"], [1, "#DCE0D5"]],
            showscale=False,
            hoverinfo="skip",
            marker_line_color="#F6F7F2",
            marker_line_width=0.6,
        )
        fig3.add_trace(dasar)
        fig3.data = (fig3.data[-1],) + tuple(fig3.data[:-1])  # dasar paling bawah
        fig3.update_layout(
            height=520,
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            font=dict(family="Instrument Sans, sans-serif", color=TINTA, size=13),
            separators=",.",
            coloraxis_colorbar=dict(title=judul, tickformat=format_skala),
        )
        st.plotly_chart(fig3, config={"displayModeBar": False})
        tanpa_data = sorted(set(daftar_provinsi) - set(peta["provinsi"]))
        if tanpa_data:
            st.caption(
                f"Abu-abu: tidak ada data {nama_tampil} pada periode ini ({', '.join(tanpa_data)})."
            )
        st.caption(
            "Batas wilayah memakai 34 provinsi, sesuai data Bank Indonesia. Papua dan Papua Barat "
            "di sini belum mencakup provinsi hasil pemekaran. Sumber peta: repositori "
            "eppofahmi/geojson-indonesia di GitHub."
        )

with tab_peringkat:
    urut = terakhir.reset_index()
    urut["kelompok"] = urut["provinsi"].apply(
        lambda p: "Provinsi pilihan" if p in terpilih else "Provinsi lain"
    )
    fig2 = px.bar(
        urut,
        x="harga",
        y="provinsi",
        orientation="h",
        color="kelompok",
        color_discrete_map={"Provinsi pilihan": KUNYIT, "Provinsi lain": HIJAU},
        labels={"harga": "Harga (Rp)", "provinsi": "", "kelompok": ""},
    )
    rapikan(fig2, 780)
    fig2.update_layout(hovermode="closest")
    fig2.update_xaxes(gridcolor=GARIS, tickformat=",.0f", title_text="Harga (Rp)")
    fig2.update_yaxes(categoryorder="total ascending", showgrid=False)
    fig2.add_vline(
        x=akhir,
        line_dash="dot",
        line_color=CABAI,
        annotation_text="Nasional",
        annotation_font_color=CABAI,
    )
    st.plotly_chart(fig2, config={"displayModeBar": False})
    st.caption(
        "Harga terakhir yang tercatat di tiap provinsi. Tanggalnya bisa berbeda satu atau dua hari "
        "bila ada hari yang datanya kosong."
    )

with tab_data:
    tabel = data.sort_values(["provinsi", "tanggal"])
    st.dataframe(tabel, hide_index=True)
    st.download_button(
        "Unduh data (CSV)",
        tabel.to_csv(index=False).encode("utf-8"),
        file_name=f"datanusa_{komoditas}.csv",
        mime="text/csv",
    )

with st.expander("Tentang data ini"):
    st.markdown(
        f"""
- **Sumber:** Pusat Informasi Harga Pangan Strategis (PIHPS) Nasional, Bank Indonesia.
  Harga di pasar tradisional, dicatat harian.
- **Periode data:** {tgl_indo(provinsi["tanggal"].min())} sampai {tgl_indo(provinsi["tanggal"].max())}.
  Data hanya ada pada hari kerja (Senin sampai Jumat).
- **Data kosong:** bila suatu provinsi tidak punya harga pada hari tertentu, hari itu dibiarkan kosong.
  "Harga terakhir" provinsi diambil dari hari terakhir yang ada datanya, jadi tanggalnya bisa berbeda
  satu atau dua hari antar provinsi.
- **Harga nasional** adalah angka yang diterbitkan Bank Indonesia. Cara hitungnya tidak dihitung ulang di sini.
- **Peta** memakai 34 provinsi, sesuai pembagian wilayah pada data sumber.
- **Cakupan:** tidak semua provinsi punya data untuk setiap komoditas. Provinsi tanpa data
  ditampilkan abu-abu di peta.
- **Nilai ekstrem** ditampilkan apa adanya sesuai data sumber, tanpa koreksi.
- **Pembaruan:** data belum diperbarui otomatis; file diunduh manual dari situs Bank Indonesia.
"""
    )

st.divider()
st.caption(
    "Sumber: Pusat Informasi Harga Pangan Strategis (PIHPS) Nasional, Bank Indonesia. "
    "Data bukan milik DataNusa; dashboard ini hanya menampilkan ulang untuk tujuan belajar."
)
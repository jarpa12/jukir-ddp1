import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import database as db
import utils

# Konfigurasi halaman web
st.set_page_config(page_title="ParkirUI - Info Parkir Kampus", layout="wide")

# Inisialisasi database
db.init_db()

st.title("🅿️ ParkirUI: Peta & Rekomendasi Parkir Universitas Indonesia")
st.write("Pantau status kepadatan parkir dan temukan lokasi parkir terdekat dari gedung tujuanmu.")

# Ambil data dari database
data_raw = db.get_all_parkiran()
kolom = ["ID", "Nama", "Lat", "Lon", "Kendaraan", "Status", "Kapasitas", "Update Terakhir"]
df = pd.DataFrame(data_raw, columns=kolom)

# --- FITUR REKOMENDASI PARKIR TERDEKAT ---
st.subheader("🧭 Rekomendasi Parkir Terdekat")
with st.container(border=True):
    col_input1, col_input2 = st.columns([2, 1])
    with col_input1:
        gedung_tujuan = st.selectbox(
            "Mau ke gedung mana hari ini?",
            options=list(utils.GEDUNG_UI.keys())
        )
    with col_input2:
        kendaraan_user = st.radio(
            "Kendaraan yang dibawa:",
            options=["Motor", "Mobil"],
            horizontal=True
        )

    df_rekomendasi = utils.cari_parkir_terdekat(df, gedung_tujuan, kendaraan_user)

    if df_rekomendasi.empty:
        st.warning(f"Maaf, semua parkiran untuk **{kendaraan_user}** sedang **Penuh** saat ini.")
    else:
        st.write(f"Top rekomendasi parkir **{kendaraan_user}** terdekat dari **{gedung_tujuan}**:")
        cols_rek = st.columns(len(df_rekomendasi))
        for idx, (_, row) in enumerate(df_rekomendasi.iterrows()):
            with cols_rek[idx]:
                badge = "🟢" if row["Status"] == "Lega" else "🟠"
                st.metric(
                    label=f"#{idx + 1} {badge} {row['Status']}",
                    value=f"{row['Jarak (m)']} meter",
                    delta=f"± {row['Jalan Kaki (menit)']} menit jalan kaki",
                    delta_color="off"
                )
                st.caption(f"**{row['Nama']}**")
                gmaps_link = f"https://www.google.com/maps/dir/?api=1&destination={row['Lat']},{row['Lon']}"
                st.link_button("Buka Rute Maps", gmaps_link, use_container_width=True)

st.markdown("---")

# --- SIDEBAR: FILTER PETA ---
st.sidebar.header("🔍 Filter Peta")
filter_kendaraan = st.sidebar.radio(
    "Jenis Kendaraan:",
    options=["Motor", "Mobil"],
    horizontal=True
)
filter_status = st.sidebar.multiselect(
    "Status Ketersediaan:",
    options=["Lega", "Ramai", "Penuh"],
    default=["Lega", "Ramai", "Penuh"]
)

df_filtered = df[
    (df["Kendaraan"] == filter_kendaraan) &
    (df["Status"].isin(filter_status))
]

# --- SIDEBAR: LAPOR KONDISI PARKIR ---
st.sidebar.markdown("---")
st.sidebar.header("📢 Lapor Kondisi Parkir")

if "pesan_lapor" in st.session_state:
    tipe, teks = st.session_state.pop("pesan_lapor")
    if tipe == "success":
        st.sidebar.success(teks)
    else:
        st.sidebar.info(teks)

with st.sidebar.form("form_lapor"):
    pilih_parkir = st.selectbox("Pilih Lokasi Parkir:", df["Nama"].tolist())
    status_baru = st.radio("Kondisi Saat Ini:", ["Lega", "Ramai", "Penuh"])
    submit = st.form_submit_button("Kirim Laporan")

    if submit:
        parkir_id = int(df[df["Nama"] == pilih_parkir]["ID"].values[0])
        berhasil_catat = db.lapor_mahasiswa(parkir_id, status_baru)

        if berhasil_catat:
            st.session_state["pesan_lapor"] = ("success", "✅ Laporan telah dicatat!")
        else:
            st.session_state["pesan_lapor"] = (
                "info",
                f"ℹ️ Status parkirannya udah **{status_baru}**."
            )
        st.rerun()

# --- PETA INTERAKTIF (FOLIUM) ---
lat_tujuan, lon_tujuan = utils.GEDUNG_UI[gedung_tujuan]
m = folium.Map(location=[lat_tujuan, lon_tujuan], zoom_start=16)

# Pin khusus untuk Gedung Tujuan (Warna Ungu)
folium.Marker(
    location=[lat_tujuan, lon_tujuan],
    tooltip=f"Tujuan: {gedung_tujuan}",
    popup=f"<b>Tujuan Anda:</b><br>{gedung_tujuan}",
    icon=folium.Icon(color="purple", icon="flag")
).add_to(m)

# Jika ada rekomendasi #1, gambar garis penghubung dari parkiran terbaik ke gedung tujuan
if not df_rekomendasi.empty:
    terbaik = df_rekomendasi.iloc[0]
    folium.PolyLine(
        locations=[[terbaik["Lat"], terbaik["Lon"]], [lat_tujuan, lon_tujuan]],
        color="blue",
        weight=4,
        dash_array="8",
        tooltip=f"Rute jalan kaki ke {gedung_tujuan} (±{terbaik['Jarak (m)']} m)"
    ).add_to(m)

# Pin untuk setiap lokasi parkiran
warna_status = {
    "Lega": "green",
    "Ramai": "orange",
    "Penuh": "red"
}

for _, row in df_filtered.iterrows():
    warna = warna_status.get(row["Status"], "blue")
    gmaps_url = f"https://www.google.com/maps/dir/?api=1&destination={row['Lat']},{row['Lon']}"

    popup_html = f"""
    <b>{row['Nama']}</b><br>
    Status: <b>{row['Status']}</b><br>
    Kendaraan: {row['Kendaraan']}<br>
    Kapasitas: ~{row['Kapasitas']} slot<br>
    Update: {row['Update Terakhir']}<br>
    <a href="{gmaps_url}" target="_blank">Buka di Google Maps</a>
    """

    folium.Marker(
        location=[row["Lat"], row["Lon"]],
        popup=folium.Popup(popup_html, max_width=250),
        tooltip=f"{row['Nama']} ({row['Status']})",
        icon=folium.Icon(color=warna, icon="info-sign")
    ).add_to(m)

# Tampilkan peta dan tabel ringkasan
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("🗺️ Peta Lokasi")
    st_folium(m, width=700, height=500)

with col2:
    st.subheader("📋 Daftar Semua Parkiran")
    st.dataframe(
        df_filtered[["Nama", "Status", "Kendaraan", "Update Terakhir"]],
        hide_index=True,
        use_container_width=True
    )
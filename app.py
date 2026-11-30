import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import database as db

# Konfigurasi halaman web
st.set_page_config(page_title="ParkirUI - Info Parkir Kampus", layout="wide")

# Inisialisasi database saat pertama kali jalan
db.init_db()

st.title("🅿️ ParkirUI: Peta Ketersediaan Parkir Universitas Indonesia")
st.write("Pantau status kepadatan parkir di area kampus secara *real-time*.")

# Ambil data dari database
data_raw = db.get_all_parkiran()
kolom = ["ID", "Nama", "Lat", "Lon", "Kendaraan", "Status", "Kapasitas", "Update Terakhir"]
df = pd.DataFrame(data_raw, columns=kolom)

# --- SIDEBAR: FILTER & LAPOR STATUS ---
st.sidebar.header("🔍 Filter Parkiran")
filter_kendaraan = st.sidebar.multiselect(
    "Jenis Kendaraan:",
    options=df["Kendaraan"].unique(),
    default=df["Kendaraan"].unique()
)
filter_status = st.sidebar.multiselect(
    "Status Ketersediaan:",
    options=["Lega", "Ramai", "Penuh"],
    default=["Lega", "Ramai", "Penuh"]
)

# Terapkan filter
df_filtered = df[
    (df["Kendaraan"].isin(filter_kendaraan)) & 
    (df["Status"].isin(filter_status))
]

st.sidebar.markdown("---")
st.sidebar.header("📢 Lapor Kondisi Parkir")
with st.sidebar.form("form_lapor"):
    pilih_parkir = st.selectbox("Pilih Lokasi Parkir:", df["Nama"].tolist())
    status_baru = st.radio("Kondisi Saat Ini:", ["Lega", "Ramai", "Penuh"])
    submit = st.form_submit_button("Kirim Laporan")
    
    if submit:
        parkir_id = int(df[df["Nama"] == pilih_parkir]["ID"].values[0])
        db.update_status_parkiran(parkir_id, status_baru)
        st.sidebar.success(f"Status {pilih_parkir} diperbarui menjadi {status_baru}!")
        st.rerun()

# --- PETA INTERAKTIF (FOLIUM) ---
# Titik tengah peta (Area UI Depok)
m = folium.Map(location=[-6.3640, 106.8286], zoom_start=15)

# Mapping warna marker berdasarkan status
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
    st.subheader("📋 Daftar Parkiran")
    st.dataframe(
        df_filtered[["Nama", "Status", "Kendaraan", "Update Terakhir"]],
        hide_index=True,
        use_container_width=True
    )
import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
from datetime import datetime
import database as db
import utils

# Konfigurasi halaman web
st.set_page_config(page_title="ParkirUI - Info Parkir Kampus", layout="wide")

# Inisialisasi database & session state login
db.init_db()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = None
if "user_name" not in st.session_state:
    st.session_state.user_name = ""

# =========================================================
# GERBANG LOGIN FULL-PAGE (TAMPIL SEBELUM MASUK KE WEB)
# =========================================================
if not st.session_state.logged_in:
    # Sembunyikan seluruh sidebar saat berada di halaman login
    st.markdown("""
        <style>
            [data-testid="stSidebar"] {display: none !important;}
            [data-testid="collapsedControl"] {display: none !important;}
        </style>
    """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    _, col_login, _ = st.columns([1, 1.3, 1])

    with col_login:
        with st.container(border=True):
            st.markdown("## 🅿️ Login ParkirUI")
            st.write("Sistem Informasi & Rekomendasi Parkir Universitas Indonesia. Pilih jenis akun untuk masuk:")

            tab_user, tab_admin = st.tabs(["🎓 User Biasa (Mahasiswa)", "🛡️ Admin (Petugas)"])

            # --- TAB 1: USER BIASA (LANGSUNG TOMBOL TANPA INPUT) ---
            with tab_user:
                st.write("Akses peta parkir real-time, rekomendasi lokasi terdekat, kalkulator tarif, dan kirim laporan kondisi parkir.")
                if st.button("🎓 Login as User Biasa", use_container_width=True):
                    st.session_state.logged_in = True
                    st.session_state.role = "user"
                    st.session_state.user_name = "Mahasiswa UI"
                    st.rerun()

            # --- TAB 2: ADMIN (USERNAME & PASSWORD) ---
            with tab_admin:
                with st.form("login_admin_form"):
                    username_admin = st.text_input("Username (Default: admin):")
                    password_admin = st.text_input("Password (Default: 1234):", type="password")
                    masuk_admin = st.form_submit_button("🛡️ Login as Admin", use_container_width=True)

                    if masuk_admin:
                        if username_admin.strip() == "admin" and password_admin == "1234":
                            st.session_state.logged_in = True
                            st.session_state.role = "admin"
                            st.session_state.user_name = "Petugas Resmi UI"
                            st.rerun()
                        else:
                            st.error("Username atau Password Admin salah!")

    st.stop()

# =========================================================
# SEMBUNYIKAN MENU ADMIN DI SIDEBAR JIKA LOGIN SEBAGAI USER BIASA
# =========================================================
if st.session_state.role != "admin":
    st.markdown("""
        <style>
            [data-testid="stSidebarNav"] ul li:nth-child(2),
            [data-testid="stSidebarNav"] li:has(a[href*="Admin"]) {
                display: none !important;
            }
        </style>
    """, unsafe_allow_html=True)

# Info akun & tombol Logout di atas sidebar
with st.sidebar:
    if st.session_state.role == "admin":
        st.success(f"🛡️ **Role:** Admin ({st.session_state.user_name})")
    else:
        st.info("🎓 **Role:** User Biasa")

    if st.button("🚪 Logout / Ganti Akun", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.session_state.user_name = ""
        st.rerun()
    st.markdown("---")

# =========================================================
# HALAMAN UTAMA APLIKASI
# =========================================================
st.title("🅿️ ParkirUI: Peta & Rekomendasi Parkir Universitas Indonesia")
st.write("Pantau status kepadatan parkir dan temukan lokasi parkir terdekat dari gedung tujuanmu.")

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

# --- KARTU RINGKASAN STATUS REAL-TIME ---
df_kendaraan = df[df["Kendaraan"] == filter_kendaraan]
jml_lega = len(df_kendaraan[df_kendaraan["Status"] == "Lega"])
jml_ramai = len(df_kendaraan[df_kendaraan["Status"] == "Ramai"])
jml_penuh = len(df_kendaraan[df_kendaraan["Status"] == "Penuh"])
total_slot = int(df_kendaraan["Kapasitas"].sum())

st.subheader(f"📊 Ringkasan Kondisi Parkir {filter_kendaraan} Saat Ini")
m1, m2, m3, m4 = st.columns(4)
m1.metric("🟢 Parkiran Lega", f"{jml_lega} Lokasi")
m2.metric("🟠 Parkiran Ramai", f"{jml_ramai} Lokasi")
m3.metric("🔴 Parkiran Penuh", f"{jml_penuh} Lokasi")
m4.metric("🅿️ Total Kapasitas", f"±{total_slot} Slot")

st.markdown("---")

# --- PETA INTERAKTIF (FOLIUM) ---
lat_tujuan, lon_tujuan = utils.GEDUNG_UI[gedung_tujuan]
m = folium.Map(location=[lat_tujuan, lon_tujuan], zoom_start=16)

folium.Marker(
    location=[lat_tujuan, lon_tujuan],
    tooltip=f"Tujuan: {gedung_tujuan}",
    popup=f"<b>Tujuan Anda:</b><br>{gedung_tujuan}",
    icon=folium.Icon(color="purple", icon="flag")
).add_to(m)

if not df_rekomendasi.empty:
    terbaik = df_rekomendasi.iloc[0]
    folium.PolyLine(
        locations=[[terbaik["Lat"], terbaik["Lon"]], [lat_tujuan, lon_tujuan]],
        color="blue",
        weight=4,
        dash_array="8",
        tooltip=f"Rute jalan kaki ke {gedung_tujuan} (±{terbaik['Jarak (m)']} m)"
    ).add_to(m)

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

st.markdown("---")

# --- KALKULATOR ESTIMASI TARIF PARKIR UI (KHUSUS MOBIL) ---
st.subheader("💰 Kalkulator Estimasi Tarif Parkir UI (Khusus Mobil)")
with st.container(border=True):
    st.caption("🚗 Berlaku khusus untuk kendaraan roda empat (**Mobil**).")
    col_t1, col_t2 = st.columns(2)
    with col_t1:
        jam_masuk = st.time_input(
            "Perkiraan Jam Masuk:",
            value=datetime.strptime("08:00", "%H:%M").time()
        )
    with col_t2:
        jam_keluar = st.time_input(
            "Perkiraan Jam Keluar:",
            value=datetime.strptime("15:00", "%H:%M").time()
        )

    durasi, estimasi_biaya, info_tarif = utils.hitung_tarif_parkir(
        jam_masuk, jam_keluar
    )

    if durasi == 0:
        st.warning(f"⚠️ {info_tarif}")
    else:
        biaya_str = f"Rp {estimasi_biaya:,.0f}".replace(",", ".")
        col_res1, col_res2 = st.columns([1, 2])
        with col_res1:
            st.metric(
                label="Estimasi Biaya Parkir Mobil",
                value=biaya_str,
                delta=f"Durasi ±{durasi} jam",
                delta_color="off"
            )
        with col_res2:
            st.info(f"ℹ️ **Rincian Tarif:** {info_tarif}")
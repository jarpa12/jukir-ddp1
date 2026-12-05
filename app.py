from pathlib import Path
import streamlit as st
import folium
from streamlit_folium import st_folium
import pandas as pd
import database as db
import utils

if "role" not in st.session_state:
    st.session_state.role = None

# Konfigurasi halaman (sidebar otomatis tertutup saat belum login)
st.set_page_config(
    page_title="ParkirUI - Info Parkir Kampus",
    page_icon="🅿️",
    layout="wide",
    initial_sidebar_state="collapsed" if st.session_state.role is None else "expanded"
)
db.init_db()


def halaman_login():
    # Sembunyikan total sidebar & tombol panahnya agar full page khusus login
    st.markdown(
        """
        <style>
        section[data-testid="stSidebar"], [data-testid="collapsedControl"] {
            display: none !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    utils.tampilkan_header(
        judul="🅿️ Selamat Datang di ParkirUI",
        subjudul="Pilih mode masuk untuk memantau ketersediaan lahan parkir di lingkungan Universitas Indonesia."
    )

    col_user, col_admin = st.columns(2)

    # Pilihan 1: User Biasa
    with col_user:
        with st.container(border=True):
            st.subheader("🎓 Masuk sebagai User Biasa")
            st.write("Akses peta parkir real-time, rekomendasi lokasi terdekat, lapor kondisi parkir, dan panduan kampus.")
            st.write("")
            if st.button("Masuk sebagai User Biasa", type="primary", use_container_width=True):
                st.session_state.role = "user"
                st.rerun()

    # Pilihan 2: Admin / Petugas Parkir
    with col_admin:
        with st.container(border=True):
            st.subheader("🛡️ Masuk sebagai Admin")
            st.write("Akses statistik jam sibuk, verifikasi kuorum laporan mahasiswa, dan pengelolaan titik parkir.")
            with st.form("form_login_admin"):
                pin = st.text_input("Masukkan PIN Petugas (Default: 1234):", type="password")
                masuk_admin = st.form_submit_button("Masuk sebagai Admin", use_container_width=True)
                if masuk_admin:
                    if pin == "1234":
                        st.session_state.role = "admin"
                        st.rerun()
                    else:
                        st.error("PIN salah! Gunakan PIN default: 1234")


def halaman_beranda():
    utils.tampilkan_header(
        judul="🅿️ ParkirUI — Peta & Rekomendasi Parkir Kampus",
        subjudul="Pantau ketersediaan lahan parkir secara real-time dan temukan kantong parkir terdekat dari gedung tujuanmu di Universitas Indonesia.",
        tampilkan_badge=True
    )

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


# --- ROUTING NAVIGASI BERDASARKAN ROLE ---
if st.session_state.role is None:
    # Tetap panggil st.navigation agar Streamlit tidak memunculkan folder pages/
    pg = st.navigation([st.Page(halaman_login, title="Login")])
    pg.run()
else:
    file_panduan = (
        "pages/2_Info_dan_Panduan.py"
        if Path("pages/2_Info_dan_Panduan.py").exists()
        else "pages/2_info_dan_panduan.py"
    )

    daftar_halaman = [
        st.Page(halaman_beranda, title="Peta & Rekomendasi", icon="🅿️", default=True),
    ]

    # Menu Admin & Statistik hanya muncul jika login sebagai Admin
    if st.session_state.role == "admin":
        daftar_halaman.append(
            st.Page("pages/1_Admin_dan_Statistik.py", title="Admin & Statistik", icon="🛡️")
        )

    daftar_halaman.append(
        st.Page(file_panduan, title="Info & Panduan", icon="ℹ️")
    )

    pg = st.navigation(daftar_halaman)

    label_role = "🛡️ Admin" if st.session_state.role == "admin" else "🎓 User Biasa"
    st.sidebar.caption(f"Mode Aktif: **{label_role}**")
    if st.sidebar.button("🚪 Keluar / Ganti Mode", use_container_width=True):
        st.session_state.role = None
        st.rerun()
    st.sidebar.markdown("---")

    pg.run()
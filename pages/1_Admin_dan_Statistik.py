import streamlit as st
import pandas as pd
import database as db

st.set_page_config(page_title="Admin & Statistik - ParkirUI", layout="wide")
db.init_db()

st.title("🛡️ Dashboard Petugas & Analisis Jam Sibuk")

# --- SISTEM LOGIN SEDERHANA (SESSION STATE) ---
if "admin_logged_in" not in st.session_state:
    st.session_state.admin_logged_in = False

tab_statistik, tab_admin = st.tabs(["📊 Statistik Jam Sibuk & Log", "🔐 Panel Petugas Parkir (Admin)"])

# ==========================================
# TAB 1: STATISTIK JAM SIBUK (PUBLIK)
# ==========================================
with tab_statistik:
    st.subheader("📈 Estimasi Tingkat Kepadatan Parkir Kampus per Jam")
    st.write("Gunakan grafik ini untuk merencanakan jam kedatangan ke kampus agar terhindar dari parkiran penuh.")

    # Data pola jam sibuk kampus UI (07:00 - 20:00) dalam persen (%)
    data_jam_sibuk = pd.DataFrame({
        "Jam": ["07:00", "08:00", "09:00", "10:00", "11:00", "12:00", "13:00", "14:00", "15:00", "16:00", "17:00", "18:00", "19:00", "20:00"],
        "Area Fasilkom & Perpusat (%)": [35, 85, 95, 90, 80, 75, 90, 95, 85, 65, 45, 30, 20, 10],
        "Area Teknik & FIB (%)": [40, 90, 98, 92, 85, 70, 88, 90, 75, 50, 35, 25, 15, 10],
        "Area FISIP & FEB (%)": [30, 80, 92, 95, 88, 80, 92, 90, 80, 60, 40, 25, 15, 10]
    }).set_index("Jam")

    st.line_chart(data_jam_sibuk)
    st.info("💡 **Insight:** Jam paling padat di seluruh area UI terjadi pada pukul **08:00–10:00** (kelas sesi pagi) dan **13:00–14:30** (kelas sesi siang).")

    st.markdown("---")
    st.subheader("🕒 Riwayat Pembaruan Status Terbaru")
    riwayat = db.get_riwayat_laporan()
    if riwayat:
        df_riwayat = pd.DataFrame(riwayat, columns=["Lokasi Parkir", "Status Baru", "Dilaporkan Oleh", "Waktu"])
        st.dataframe(df_riwayat, hide_index=True, use_container_width=True)
    else:
        st.caption("Belum ada riwayat perubahan status yang tercatat.")

# ==========================================
# TAB 2: PANEL PETUGAS PARKIR (BUTUH PIN)
# ==========================================
with tab_admin:
    if not st.session_state.admin_logged_in:
        st.warning("Halaman ini khusus untuk petugas parkir UI / admin sistem.")
        pin_input = st.text_input("Masukkan PIN Petugas (Default: 1234):", type="password")
        if st.button("Masuk"):
            if pin_input == "1234":
                st.session_state.admin_logged_in = True
                st.rerun()
            else:
                st.error("PIN salah! Coba lagi.")
    else:
        col_head, col_logout = st.columns([4, 1])
        with col_head:
            st.success("✅ Login sebagai Petugas Parkir UI")
        with col_logout:
            if st.button("Logout", use_container_width=True):
                st.session_state.admin_logged_in = False
                st.rerun()

        data_raw = db.get_all_parkiran()
        kolom = ["ID", "Nama", "Lat", "Lon", "Kendaraan", "Status", "Kapasitas", "Update Terakhir"]
        df = pd.DataFrame(data_raw, columns=kolom)

        col1, col2 = st.columns(2)

        # Fitur A: Update Status Cepat oleh Petugas
        with col1:
            st.subheader("🔄 Update Status Resmi")
            with st.form("admin_update_form"):
                pilih_lokasi = st.selectbox("Pilih Area Parkir:", df["Nama"].tolist())
                status_resmi = st.selectbox("Tetapkan Status Resmi:", ["Lega", "Ramai", "Penuh"])
                if st.form_submit_button("Simpan Status Resmi", use_container_width=True):
                    p_id = int(df[df["Nama"] == pilih_lokasi]["ID"].values[0])
                    db.update_status_parkiran(p_id, status_resmi, pelapor="Petugas Resmi UI")
                    st.success(f"Status {pilih_lokasi} resmi diubah menjadi {status_resmi}!")
                    st.rerun()

            st.markdown("---")
            st.subheader("🗑️ Hapus Titik Parkir")
            with st.form("admin_delete_form"):
                hapus_lokasi = st.selectbox("Pilih Parkiran yang Dihapus:", df["Nama"].tolist())
                if st.form_submit_button("Hapus Data", type="primary", use_container_width=True):
                    p_id = int(df[df["Nama"] == hapus_lokasi]["ID"].values[0])
                    db.hapus_parkiran(p_id)
                    st.warning(f"{hapus_lokasi} telah dihapus dari database.")
                    st.rerun()

        # Fitur B: Tambah Lokasi Parkir Baru (Mempermudah input data lapangan)
        with col2:
            st.subheader("➕ Tambah Titik Parkir Baru")
            with st.form("admin_add_form"):
                nama_baru = st.text_input("Nama Parkiran (misal: Parkiran Motor FH UI)")
                lat_baru = st.number_input("Latitude (contoh: -6.3644)", value=-6.3640, format="%.6f")
                lon_baru = st.number_input("Longitude (contoh: 106.8286)", value=106.8285, format="%.6f")
                kendaraan_baru = st.selectbox("Jenis Kendaraan:", ["Motor", "Mobil", "Mobil & Motor"])
                kapasitas_baru = st.number_input("Estimasi Kapasitas Slot:", min_value=10, max_value=1000, value=100, step=10)
                status_awal = st.selectbox("Status Awal:", ["Lega", "Ramai", "Penuh"])

                if st.form_submit_button("Tambahkan ke Peta", use_container_width=True):
                    if nama_baru.strip() == "":
                        st.error("Nama parkiran tidak boleh kosong!")
                    else:
                        db.tambah_parkiran(nama_baru, lat_baru, lon_baru, kendaraan_baru, status_awal, kapasitas_baru)
                        st.success(f"Berhasil menambahkan {nama_baru}!")
                        st.rerun()
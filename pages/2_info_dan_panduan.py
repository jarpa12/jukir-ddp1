import streamlit as st
import utils

st.set_page_config(page_title="Info & Panduan - ParkirUI", layout="wide")

# Proteksi halaman: wajib login lewat halaman utama dulu
if not st.session_state.get("logged_in", False):
    st.warning("🔒 Silakan login terlebih dahulu melalui halaman utama (**app**) untuk mengakses halaman ini.")
    st.stop()

if st.session_state.get("role") != "admin":
    st.markdown("""
        <style>
            [data-testid="stSidebarNav"] ul li:nth-child(2),
            [data-testid="stSidebarNav"] li:has(a[href*="Admin"]) {
                display: none !important;
            }
        </style>
    """, unsafe_allow_html=True)

with st.sidebar:
    if st.session_state.get("role") == "admin":
        st.success(f"🛡️ **Role:** Admin ({st.session_state.get('user_name')})")
    else:
        st.info("🎓 **Role:** User Biasa")

    if st.button("🚪 Logout / Ganti Akun", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.role = None
        st.session_state.user_name = ""
        st.rerun()

utils.tampilkan_header(
    judul="ℹ️ Informasi & Panduan ParkirUI",
    subjudul="Panduan penggunaan aplikasi, jam operasional gerbang UI, serta profil tim pengembang."
)

tab1, tab2, tab3 = st.tabs([
    "📖 Cara Menggunakan Aplikasi",
    "🚧 Aturan & Jam Operasional UI",
    "👥 Tim Pengembang"
])

with tab1:
    st.subheader("Panduan Fitur Utama")

    with st.expander("1. Membaca Indikator Warna Peta", expanded=True):
        st.markdown("""
        Setiap penanda (*marker*) lokasi parkir memiliki warna sesuai laporan kondisi terkini:
- 🟢 **Hijau (Lega):** Kapasitas parkir masih banyak tersedia.
- 🟠 **Oranye (Ramai):** Parkiran mulai padat, tetapi masih ada ruang tersisa.
- 🔴 **Merah (Penuh):** Area parkir sudah penuh, disarankan mencari alternatif terdekat.
- 🟣 **Ungu (Gedung Tujuan):** Lokasi gedung fakultas atau tujuan akhir kamu.
        """)

    with st.expander("2. Mencari Parkiran Terdekat (Rekomendasi)", expanded=True):
        st.markdown("""
1. Pilih **Gedung Tujuan** kamu di UI pada kotak rekomendasi di halaman utama.
2. Pilih **Jenis Kendaraan** (Motor atau Mobil) yang dibawa.
3. Sistem akan menghitung jarak lurus menggunakan **Rumus Haversine** dan mengurutkan 3 lokasi parkir terdekat yang statusnya belum penuh.
        """)

    with st.expander("3. Melaporkan Kondisi Parkir (Crowdsourcing)", expanded=True):
        st.markdown("""
        Bantu mahasiswa lain dengan melaporkan kondisi parkiran secara *real-time*:
1. Buka form **Lapor Kondisi Parkir** di *sidebar* kiri halaman utama.
2. Pilih lokasi parkiran yang baru saja kamu kunjungi.
3. Pilih status terbaru (**Lega**, **Ramai**, atau **Penuh**) lalu klik **Kirim Laporan**.
4. Setelah terkumpul minimal **8 laporan** dengan status yang sama, sistem akan mengirim notifikasi ke petugas parkir UI untuk diverifikasi dan diperbarui di peta.
        """)

with tab2:
    st.subheader("Informasi Parkir Kampus UI Depok")
    st.info("💡 **Tips Jam Sibuk:** Area Gedung Fakultas biasanya mulai penuh pukul **08.30 – 13.00 WIB**. Gunakan parkiran **Balairung**, **Perpusat**, atau **Masjid UI** sebagai alternatif terdekat.")

    st.markdown("""
    | Area / Gerbang Masuk | Jam Operasional Umum | Keterangan |
    | :--- | :--- | :--- |
    | **Gerbang Utama (Margonda)** | 24 Jam | Akses utama semua kendaraan |
    | **Gerbang Kukusan Teknik (Kutek)** | 05.30 – 22.00 WIB | Dekat FT, Vokasi, dan FMIPA |
    | **Gerbang Pondok Cina (Pocin)** | 05.30 – 22.00 WIB | Akses khusus pejalan kaki & stasiun |
    """)

    st.markdown("""
    **Tata Tertib Ringkas:**
- Wajib membawa STNK dan mengenakan helm berstandar SNI bagi pengendara motor.
- Dilarang memarkir kendaraan di bahu jalan lingkar UI atau area trotoar pejalan kaki.
- Simpan barang berharga dan kunci ganda kendaraan sebelum meninggalkan area parkir.
    """)

with tab3:
    st.subheader("Kelompok DDP1 — ParkirUI")
    st.markdown("Aplikasi ini dikembangkan untuk memenuhi tugas proyek pemrograman **Dasar-Dasar Pemrograman 1 (DDP1) Fasilkom UI**.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        **Anggota 1**
- **Nama:** Muhammad Fajar Dzikrullah Darussalam
- **NPM:** 2606806654
- **Peran:** Backend, Database SQLite & Algoritma Haversine
        """)
    with col2:
        st.markdown("""
        **Anggota 2**
- **Nama:** [Nama Lengkap Anggota 2]
- **NPM:** [NPM Anggota 2]
- **Peran:** Frontend Peta Interaktif & Halaman Panduan
        """)
    with col3:
        st.markdown("""
        **Anggota 3**
- **Nama:** [Nama Lengkap Anggota 3]
- **NPM:** [NPM Anggota 3]
- **Peran:** Data Koordinat UI, Dokumentasi & Video Demo
        """)
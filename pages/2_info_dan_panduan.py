import streamlit as st
import utils

utils.tampilkan_header(
    judul="ℹ️ Informasi & Panduan ParkirUI",
    subjudul="Panduan penggunaan aplikasi, jam operasional gerbang UI, serta profil tim pengembang."
)

st.title("ℹ️ Informasi & Panduan ParkirUI")
st.markdown("Panduan penggunaan aplikasi, informasi parkir di lingkungan Universitas Indonesia, serta profil tim pengembang.")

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
        1. Pilih **Jenis Kendaraan** (Motor atau Mobil) pada panel sebelah kiri.
        2. Pilih **Gedung Tujuan** kamu di UI.
        3. Sistem akan menghitung jarak lurus menggunakan **Rumus Haversine** dan mengurutkan 3 lokasi parkir terdekat yang statusnya belum penuh.
        """)

    with st.expander("3. Melaporkan Kondisi Parkir (Crowdsourcing)", expanded=True):
        st.markdown("""
        Bantu mahasiswa lain dengan memperbarui status parkiran secara *real-time*:
        1. Buka menu **Update Status Parkiran** di halaman utama.
        2. Pilih lokasi parkiran yang baru saja kamu kunjungi.
        3. Pilih status terbaru (**Lega**, **Ramai**, atau **Penuh**) lalu klik **Kirim Laporan**.
        """)

with tab2:
    st.subheader("Informasi Parkir Kampus UI Depok")
    st.info("💡 **Tips Jam Sibuk:** Area Fasilkom, FH, dan FIB biasanya mulai penuh pukul **08.30 – 13.00 WIB**. Gunakan parkiran **Balairung** atau **Perpusat** sebagai alternatif terdekat.")

    st.markdown("""
    | Area / Gerbang Masuk | Jam Operasional Umum | Keterangan |
    | :--- | :--- | :--- |
    | **Gerbang Utama (Margonda)** | 24 Jam | Akses utama semua kendaraan |
    | **Gerbang Kukusan Teknik (Kutek)** | 05.30 – 22.00 WIB | Dekat FT, Vokasi, dan FMIPA |
    | **Gerbang Barel (Belakang Rel)** | 05.30 – 22.00 WIB | Dekat Fasilkom, FH, dan Stasiun UI |
    | **Gerbang Pondok Cina (Pocin)** | 05.30 – 22.00 WIB | Akses khusus pejalan kaki & stasiun |
    """)

    st.markdown("""
    **Tata Tertib Ringkas:**
    * Wajib membawa STNK dan mengenakan helm berstandar SNI bagi pengendara motor.
    * Dilarang memarkir kendaraan di bahu jalan lingkar UI atau area trotoar pejalan kaki.
    * Simpan barang berharga dan kunci ganda kendaraan sebelum meninggalkan area parkir.
    """)

with tab3:
    st.subheader("Kelompok DDP1 — ParkirUI")
    st.markdown("Aplikasi ini dikembangkan untuk memenuhi tugas proyek pemrograman **Dasar-Dasar Pemrograman 1 (DDP1) Fasilkom UI**.")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("""
        **Anggota 1**
        * **Nama:** [Nama Lengkap Anggota 1]
        * **NPM:** [NPM Anggota 1]
        * **Peran:** Backend, Database SQLite & Algoritma Haversine
        """)
    with col2:
        st.markdown("""
        **Anggota 2**
        * **Nama:** [Nama Lengkap Anggota 2]
        * **NPM:** [NPM Anggota 2]
        * **Peran:** Frontend Peta Interaktif & Halaman Panduan
        """)
    with col3:
        st.markdown("""
        **Anggota 3**
        * **Nama:** [Nama Lengkap Anggota 3]
        * **NPM:** [NPM Anggota 3]
        * **Peran:** Data Koordinat UI, Dokumentasi & Video Demo
        """)
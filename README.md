# 🅿️ ParkirUI — Peta & Rekomendasi Parkir Universitas Indonesia

**ParkirUI** adalah aplikasi web berbasis **Streamlit** yang membantu sivitas akademika Universitas Indonesia (UI) memantau kondisi kepadatan lahan parkir secara *real-time*, menemukan lokasi parkir terdekat dari gedung tujuan, serta menghitung estimasi tarif parkir kendaraan roda empat di lingkungan Kampus UI Depok.

Aplikasi ini dikembangkan sebagai proyek akhir mata kuliah **Dasar-Dasar Pemrograman 1 (DDP1) — Fakultas Ilmu Komputer Universitas Indonesia**.

---

## ✨ Fitur Utama

1. **Gerbang Autentikasi Berbasis Role**
   * **User Biasa (Mahasiswa):** Masuk langsung dalam satu klik untuk mengakses peta parkir, rekomendasi lokasi terdekat, pelaporan kondisi, kalkulator tarif, dan panduan kampus.
   * **Admin (Petugas Parkir UI):** Akses terproteksi kredensial khusus untuk memverifikasi laporan mahasiswa dan mengelola titik lokasi parkir.

2. **Peta Interaktif & Ringkasan Kondisi Real-Time**
   * Menampilkan **20 titik parkir riil** di Kampus UI Depok (**10 lokasi Motor** dan **10 lokasi Mobil**) menggunakan **Folium**.
   * Indikator warna penanda status: 🟢 **Lega**, 🟠 **Ramai**, 🔴 **Penuh**, dan 🟣 **Gedung Tujuan**.
   * Dilengkapi filter jenis kendaraan, filter status, kartu metrik ringkasan slot tersedia, serta tautan navigasi langsung ke **Google Maps**.

3. **Rekomendasi Parkir Terdekat (Algoritma Haversine)**
   * Menghitung jarak lurus (*great-circle distance*) dari gedung fakultas/tujuan pilihan pengguna ke seluruh lokasi parkir yang masih tersedia.
   * Menampilkan **3 rekomendasi parkir terdekat** beserta estimasi jarak (meter), perkiraan waktu tempuh jalan kaki (menit), dan garis rute di peta.

4. **Pelaporan Crowdsourcing & Verifikasi Kuorum**
   * Mahasiswa dapat mengirimkan laporan kondisi terbaru di setiap titik parkir.
   * Laporan ditampung terlebih dahulu di database; apabila terkumpul minimal **8 laporan** dengan usulan status yang sama, sistem akan mengirim notifikasi ke **Panel Admin** untuk diverifikasi sebelum status resmi di peta diperbarui.

5. **Kalkulator Estimasi Tarif Parkir UI (Khusus Mobil)**
   * Menghitung durasi parkir (pembulatan ke atas per jam) dan estimasi biaya parkir progresif harian khusus kendaraan roda empat (**Rp7.000** untuk jam pertama dan **Rp3.500** per jam berikutnya, dengan batas maksimal harian **Rp21.000**).

6. **Dashboard Admin & Analisis Jam Sibuk**
   * Grafik estimasi kepadatan parkir per jam (`07:00 – 20:00 WIB`) dan tabel log riwayat perubahan status.
   * Manajemen data titik parkir oleh petugas (**Tambah**, **Update Status Resmi**, dan **Hapus** lokasi parkir).

---

## 🛠️ Teknologi yang Digunakan

* **Bahasa Pemrograman:** Python 3
* **Framework Web:** Streamlit
* **Pemetaan Interaktif:** Folium & `streamlit-folium`
* **Pengolahan Data:** Pandas
* **Database:** SQLite (`sqlite3`)

---

## 📂 Struktur Proyek

```text
jukir-ddp1/
├── .streamlit/
│   └── config.toml               # Konfigurasi tema & tampilan antarmuka Streamlit
├── assets/
│   ├── banner.html               # Komponen header/banner kustom
│   └── style.css                 # Styling CSS tambahan
├── pages/
│   ├── sidebar/                  # Modul pendukung komponen sidebar
│   ├── 1_Admin_dan_Statistik.py  # Grafik jam sibuk, riwayat log, & panel verifikasi admin
│   └── 2_info_dan_panduan.py     # Panduan penggunaan, jam operasional gerbang UI, & profil tim
├── .gitignore                    # Pengecualian file lokal (*.db, __pycache__, .venv)
├── app.py                        # Halaman utama (gerbang login, rekomendasi, peta, & kalkulator tarif)
├── database.py                   # Manajemen database SQLite, seeding data awal, & logika kuorum
├── README.md                     # Dokumentasi proyek
├── requirements.txt              # Daftar dependensi library Python
└── utils.py                      # Koordinat gedung UI, rumus Haversine, & perhitungan tarif parkir
```

*(Catatan: File database `parkir_ui.db` akan dibuat secara otomatis oleh `database.py` saat aplikasi pertama kali dijalankan).*

---

## 🚀 Cara Menjalankan Secara Lokal

1. **Clone repository ini:**
   ```bash
   git clone <URL_REPOSITORY_GITHUB_KAMU>
   cd jukir-ddp1
   ```

2. **Instal seluruh dependensi:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan aplikasi Streamlit:**
   ```bash
   streamlit run app.py
   ```

4. Buka alamat lokal yang muncul di terminal (biasanya `http://localhost:8501`) melalui browser.

---

## 🔐 Akun Demo / Akses Login

* **User Biasa (Mahasiswa):** Pilih tab **User Biasa (Mahasiswa)** lalu klik tombol **Login as User Biasa**.
* **Admin (Petugas Parkir):** Pilih tab **Admin (Petugas)** dan masukkan kredensial berikut:
  * **Username:** `admin`
  * **Password:** `1234`

---

## 👥 Tim Pengembang

Proyek ini disusun oleh Kelompok DDP1 Fasilkom UI:

| Nama Lengkap | NPM | Kontribusi |
| :--- | :--- | :--- |
| Muhammad Fajar Dzikrullah Darussalam | `2606806654` | Backend, Database SQLite & Algoritma Haversine |
| Zaidan Iriyadi | `2606888622` | Membuat Konsep Video |
| Lalu Ragil Azzuhra Ramadhan | `2606748521` | Mengedit Video |
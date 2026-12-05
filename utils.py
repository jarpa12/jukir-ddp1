import math
from pathlib import Path
import streamlit as st
from datetime import datetime, date

# Daftar koordinat gedung/tujuan populer di UI Depok (Latitude, Longitude)
GEDUNG_UI = {
    "Gedung Baru Fasilkom UI": (-6.370269191033357, 106.82778721870388),
    "Gedung Lama Fasilkom UI": (-6.3642, 106.8285),
    "Perpustakaan Pusat (Perpusat)": (-6.365018802344897, 106.82929054521713),
    "Balairung UI": (-6.367512740681399, 106.83016348330732),
    "Fakultas Teknik (FT)": (-6.362138130289634, 106.82459739655404),
    "Fakultas Ilmu Pengetahuan Budaya (FIB)": (-6.362838050520286, 106.82813473727678),
    "Fakultas Ilmu Sosial & Ilmu Politik (FISIP)": (-6.361633738246376, 106.83000948700881),
    "Fakultas Ilmu Administrasi (FIA)": (-6.362928252485178, 106.82893514282972),
    "Fakultas Ekonomi & Bisnis (FEB)": (-6.359662662584739, 106.82599594870283),
    "Fakultas Hukum (FH)": (-6.364545275509245, 106.83193438510416),
    "Fakultas Psikologi (FPsi)": (-6.362526964113297, 106.83052681029187),
    "Fakultas MIPA (FMIPA)": (-6.368602079493644, 106.82719565447125),
    "Rumpun Ilmu Kesehatan (RIK)": (-6.371047314623296, 106.8299557308988),
    "Program Pendidikan Vokasi UI": (-6.369568578866214, 106.82041388585696),
    "Stasiun UI": (-6.36072946369951, 106.83176498979682),
}

def hitung_jarak_haversine(lat1, lon1, lat2, lon2):
    """Menghitung jarak antara dua koordinat dalam satuan meter."""
    R = 6371000  # Radius bumi dalam meter

    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lon2 - lon1)

    a = (
        math.sin(delta_phi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(delta_lambda / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    jarak_meter = R * c
    return round(jarak_meter)

def cari_parkir_terdekat(df_parkir, nama_gedung, jenis_kendaraan):
    """
    Mencari maksimal 3 parkiran terdekat yang statusnya TIDAK 'Penuh'
    dan sesuai dengan jenis kendaraan pengguna.
    """
    lat_tujuan, lon_tujuan = GEDUNG_UI[nama_gedung]

    # 1. Filter: abaikan parkiran yang statusnya 'Penuh'
    df_tersedia = df_parkir[df_parkir["Status"] != "Penuh"].copy()

    # 2. Filter: sesuaikan dengan jenis kendaraan ('Motor' atau 'Mobil')
    df_tersedia = df_tersedia[df_tersedia["Kendaraan"] == jenis_kendaraan]

    if df_tersedia.empty:
        return df_tersedia

    # 3. Hitung jarak dari gedung tujuan ke setiap parkiran
    daftar_jarak = []
    estimasi_jalan = []

    for _, row in df_tersedia.iterrows():
        jarak = hitung_jarak_haversine(lat_tujuan, lon_tujuan, row["Lat"], row["Lon"])
        daftar_jarak.append(jarak)
        # Asumsi kecepatan jalan kaki rata-rata mahasiswa ~80 meter/menit
        menit = max(1, round(jarak / 80))
        estimasi_jalan.append(menit)

    df_tersedia["Jarak (m)"] = daftar_jarak
    df_tersedia["Jalan Kaki (menit)"] = estimasi_jalan

    # 4. Urutkan dari jarak paling dekat, ambil 3 teratas
    df_hasil = df_tersedia.sort_values(by="Jarak (m)", ascending=True).head(3)
    return df_hasil

def tampilkan_header(judul, subjudul, tampilkan_badge=False):
    """Membaca file CSS & HTML dari folder assets/ lalu menampilkannya ke Streamlit."""
    base_dir = Path(__file__).resolve().parent
    css_path = base_dir / "assets" / "style.css"
    html_path = base_dir / "assets" / "banner.html"

    # 1. Muat CSS
    with open(css_path, "r", encoding="utf-8") as f_css:
        st.markdown(f"<style>{f_css.read()}</style>", unsafe_allow_html=True)

    # 2. Siapkan badge legenda warna (khusus halaman utama)
    badge_html = ""
    if tampilkan_badge:
        badge_html = (
            '<div class="badge-row">'
            '<span class="status-pill">🟢 Lega: Slot Banyak</span>'
            '<span class="status-pill">🟠 Ramai: Mulai Padat</span>'
            '<span class="status-pill">🔴 Penuh: Cari Alternatif</span>'
            '<span class="status-pill">🟣 Gedung Tujuan</span>'
            '</div>'
        )

    # 3. Muat HTML & hapus indentasi agar tidak terbaca sebagai blok kode oleh Markdown
    with open(html_path, "r", encoding="utf-8") as f_html:
        raw_html = f_html.read().format(
            judul=judul,
            subjudul=subjudul,
            badge_html=badge_html
        )
        clean_html = "\n".join(line.strip() for line in raw_html.splitlines())
        st.markdown(clean_html, unsafe_allow_html=True)

def hitung_tarif_parkir(jam_masuk, jam_keluar):
    """
    Menghitung estimasi durasi (pembulatan ke atas per jam) dan tarif parkir khusus Mobil di Kampus UI.
    Mengembalikan tuple (durasi_jam, total_tarif, keterangan).
    """
    dt_masuk = datetime.combine(date.today(), jam_masuk)
    dt_keluar = datetime.combine(date.today(), jam_keluar)

    if dt_keluar <= dt_masuk:
        return 0, 0, "Jam keluar harus lebih akhir daripada jam masuk."

    selisih_detik = (dt_keluar - dt_masuk).total_seconds()
    durasi_jam = int(-(-selisih_detik // 3600))  # Pembulatan ke atas per jam

    tarif_awal = 7000
    tarif_berikutnya = 3500
    tarif_maks = 21000  # Batas tarif harian maksimal mobil

    if durasi_jam == 1:
        total = tarif_awal
    else:
        total = tarif_awal + (durasi_jam - 1) * tarif_berikutnya

    total = min(total, tarif_maks)

    keterangan = (
        "Dikenakan tarif parkir umum (mengacu pada ketentuan pengelola parkir kampus, "
        "seperti Rp7.000 untuk jam pertama dan Rp3.500 per jam berikutnya dengan batas harian "
        "sesuai aturan yang berlaku, estimasi maks. Rp21.000/hari)."
    )

    return durasi_jam, total, keterangan
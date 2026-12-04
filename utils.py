import math

# Daftar koordinat gedung/tujuan populer di UI Depok (Latitude, Longitude)
GEDUNG_UI = {
    "Gedung Baru Fasilkom UI": (-6.370216489277029, 106.82709373549889),
    "Gedung Lama Fasilkom UI": (-6.3642, 106.8285),
    "Perpustakaan Pusat (Perpusat)": (-6.365018802344897, 106.82929054521713),
    "Balairung UI": (-6.367512740681399, 106.83016348330732),
    "Fakultas Teknik (FT)": (-6.362138130289634, 106.82459739655404),
    "Fakultas Ilmu Pengetahuan Budaya (FIB)": (-6.362838050520286, 106.82813473727678),
    "Fakultas Ilmu Sosial & Ilmu Politik (FISIP)": (-6.361633738246376, 106.83000948700881),
    "Fakultas Ilmu Administrasi (FIA)": (-6.362928252485178, 106.82893514282972),
    "Fakultas Ekonomi & Bisnis (FEB)": (-6.359662662584739, 106.82599594870283),
    "Fakultas Hukum (FH)": (-6.364545275509245, 106.83193438510416),
    "Fakultas Psikologi (FPsi)": (--6.362526964113297, 106.83052681029187),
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
    df_tersedia = df_tersedia[
        df_tersedia["Kendaraan"].str.contains(jenis_kendaraan, case=False, na=False)
    ]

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
import sqlite3
from datetime import datetime

DB_NAME = "parkir_ui.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Tabel 1: Master data lokasi parkir
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS parkiran (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama TEXT NOT NULL,
            lat REAL NOT NULL,
            lon REAL NOT NULL,
            jenis_kendaraan TEXT NOT NULL,
            status TEXT NOT NULL,
            kapasitas INTEGER NOT NULL,
            terakhir_update TEXT NOT NULL
        )
    """)

    # Tabel 2: Log riwayat perubahan status parkir
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS riwayat_laporan (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_parkiran TEXT NOT NULL,
            status_baru TEXT NOT NULL,
            pelapor TEXT NOT NULL,
            waktu TEXT NOT NULL
        )
    """)
    
    # Seed data awal jika tabel parkiran masih kosong
    cursor.execute("SELECT COUNT(*) FROM parkiran")
    if cursor.fetchone()[0] == 0:
        waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M")
        data_awal = [
            ("Parkiran Motor Fasilkom (Gedung Lama)", -6.3644, 106.8286, "Motor", "Lega", 150, waktu_sekarang),
            ("Parkiran Perpusat (Crystal of Knowledge)", -6.3647, 106.8315, "Mobil & Motor", "Ramai", 300, waktu_sekarang),
            ("Parkiran FIB UI", -6.3635, 106.8260, "Motor", "Penuh", 120, waktu_sekarang),
            ("Parkiran Fakultas Teknik (FT)", -6.3621, 106.8240, "Mobil & Motor", "Lega", 250, waktu_sekarang),
            ("Parkiran FISIP UI", -6.3612, 106.8295, "Mobil & Motor", "Ramai", 200, waktu_sekarang)
        ]
        cursor.executemany("""
            INSERT INTO parkiran (nama, lat, lon, jenis_kendaraan, status, kapasitas, terakhir_update)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, data_awal)
        
    conn.commit()
    conn.close()

def get_all_parkiran():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM parkiran")
    rows = cursor.fetchall()
    conn.close()
    return rows

def update_status_parkiran(parkir_id, status_baru, pelapor="Mahasiswa"):
    conn = get_connection()
    cursor = conn.cursor()
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # Ambil nama parkiran untuk dicatat di riwayat
    cursor.execute("SELECT nama FROM parkiran WHERE id = ?", (parkir_id,))
    hasil = cursor.fetchone()
    
    cursor.execute("""
        UPDATE parkiran 
        SET status = ?, terakhir_update = ? 
        WHERE id = ?
    """, (status_baru, waktu_sekarang, parkir_id))
    
    if hasil:
        cursor.execute("""
            INSERT INTO riwayat_laporan (nama_parkiran, status_baru, pelapor, waktu)
            VALUES (?, ?, ?, ?)
        """, (hasil[0], status_baru, pelapor, waktu_sekarang))
        
    conn.commit()
    conn.close()

def tambah_parkiran(nama, lat, lon, jenis_kendaraan, status, kapasitas):
    conn = get_connection()
    cursor = conn.cursor()
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute("""
        INSERT INTO parkiran (nama, lat, lon, jenis_kendaraan, status, kapasitas, terakhir_update)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (nama, lat, lon, jenis_kendaraan, status, kapasitas, waktu_sekarang))
    conn.commit()
    conn.close()

def hapus_parkiran(parkir_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM parkiran WHERE id = ?", (parkir_id,))
    conn.commit()
    conn.close()

def get_riwayat_laporan():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT nama_parkiran, status_baru, pelapor, waktu FROM riwayat_laporan ORDER BY id DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()
    return rows
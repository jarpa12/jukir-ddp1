import sqlite3
from datetime import datetime

DB_NAME = "parkir_ui.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    
    # Membuat tabel parkiran jika belum ada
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
    
    # Cek apakah tabel masih kosong, jika ya, isi dengan data awal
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

def update_status_parkiran(parkir_id, status_baru):
    conn = get_connection()
    cursor = conn.cursor()
    waktu_sekarang = datetime.now().strftime("%Y-%m-%d %H:%M")
    cursor.execute("""
        UPDATE parkiran 
        SET status = ?, terakhir_update = ? 
        WHERE id = ?
    """, (status_baru, waktu_sekarang, parkir_id))
    conn.commit()
    conn.close()
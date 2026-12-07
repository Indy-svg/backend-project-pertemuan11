import os
from datetime import timedelta
from dotenv import load_dotenv

# Membaca file .env (jika ada) SEBELUM class Config dibuat
load_dotenv()


class Config:
    # Konfigurasi RDBMS MySQL (Pertemuan 6 & 7)
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "mysql+pymysql://root:@localhost/db_backend_stikom"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Konfigurasi NoSQL MongoDB (Pertemuan 9)
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "db_backend_logs")

    # Konfigurasi keamanan JWT (Pertemuan 11)
    # Kunci rahasia dibaca dari .env (tidak ditulis di kode) dan wajib minimal 32 karakter.
    # Nilai bawaan di bawah HANYA untuk pengembangan lokal bila .env belum dibuat.
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "stikom-bwi-dev-only-jwt-key-ganti-lewat-env-2026")
    # Masa berlaku token (bawaan 2 jam = 7200 detik). Untuk demo token kedaluwarsa, isi JWT_EXPIRES_SECONDS=10 di .env.
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv("JWT_EXPIRES_SECONDS", "7200")))

from pymongo import MongoClient
from app.config import Config

# Satu koneksi MongoDB bersama untuk seluruh modul (log aktivitas, audit galat, audit autentikasi)
client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
db = client[Config.MONGO_DB_NAME]

log_collection = db['activity_logs']      # Pertemuan 9: log aktivitas
error_collection = db['error_logs']       # Pertemuan 10: audit galat 500
audit_collection = db['auth_audit_logs']  # Pertemuan 11: audit login berhasil / gagal

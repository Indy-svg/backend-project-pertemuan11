"""Jalankan:  python cek_koneksi.py
Mengecek MySQL & MongoDB satu per satu, dan membuat database MySQL jika belum ada."""
import sys
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from pymongo import MongoClient
from app.config import Config

print("Python:", sys.version.split()[0])
ok = True

# ---- MySQL ----
print("\n[1] MySQL:", Config.SQLALCHEMY_DATABASE_URI)
try:
    url = make_url(Config.SQLALCHEMY_DATABASE_URI)
    server_url = url.set(database=None)  # konek ke server tanpa memilih database
    with create_engine(server_url).connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS `{url.database}`"))
        conn.commit()
    with create_engine(url).connect() as conn:
        conn.execute(text("SELECT 1"))
    print(f"    OK - server aktif & database {url.database} tersedia.")
except Exception as e:
    ok = False
    print("    GAGAL:", str(e).splitlines()[0][:150])
    print("    -> Nyalakan MySQL di XAMPP/Laragon, cek user/password pada DATABASE_URL di .env")

# ---- MongoDB ----
print("\n[2] MongoDB:", Config.MONGO_URI)
try:
    c = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=3000)
    c.admin.command("ping")
    print("    OK - MongoDB aktif, versi", c.server_info()["version"])
except Exception as e:
    ok = False
    print("    GAGAL:", str(e).splitlines()[0][:150])
    print("    -> Pastikan service MongoDB berjalan (Windows: services.msc > MongoDB Server > Start)")

print("\nHASIL:", "SEMUA SIAP, jalankan python run.py" if ok else "Ada yang belum siap, perbaiki yang GAGAL dulu.")

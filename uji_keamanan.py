"""Pengujian MATRIKS KEAMANAN (JWT + RBAC + audit login) terhadap server yang SEDANG BERJALAN.

Cara pakai (server harus aktif di terminal lain, jalankan dari folder proyek):
    python uji_keamanan.py                       # default http://127.0.0.1:5000
    python uji_keamanan.py http://127.0.0.1:5001

Skrip membuat akun uji baru (nama acak) tiap dijalankan, sehingga aman diulang.
Hasil dicetak ke terminal dan disimpan di docs/hasil_uji_keamanan.md.
"""
import base64
import json
import os
import secrets
import sys
import time
import urllib.error
import urllib.request

BASE = (sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000").rstrip("/")
JSON_CT = "application/json"
SUFFIX = secrets.token_hex(3)
USER_NAME, ADMIN_NAME = f"mhs_{SUFFIX}", f"adm_{SUFFIX}"
USER_PASS, ADMIN_PASS = "Password123", "Admin123!"
DUMMY_ID = "0" * 24  # ObjectId valid secara format, dokumennya tidak ada


def kirim(method, path, body=None, token=None, auth_header=None, content_type=JSON_CT):
    data = None
    if body is not None:
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, method=method)
    if data is not None and content_type:
        req.add_header("Content-Type", content_type)
    if auth_header is not None:
        req.add_header("Authorization", auth_header)
    elif token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.read().decode()
    except urllib.error.HTTPError as e:
        return e.code, e.read().decode()
    except urllib.error.URLError as e:
        print(f"\n[GAGAL] Tidak bisa terhubung ke {BASE}: {e.reason}")
        print("        Pastikan server berjalan (python run.py) di terminal lain.")
        sys.exit(1)


def ringkas(teks):
    try:
        s = json.dumps(json.loads(teks), ensure_ascii=False)
    except ValueError:
        return "(BUKAN JSON) " + teks.strip().replace("\n", " ")[:80]
    # token panjang dipotong agar tabel rapi
    return (s[:105] + "...") if len(s) > 108 else s


hasil = []


def uji(kode, nama, expected, method, path, body=None, token=None, auth_header=None,
        harus_memuat=None, content_type=JSON_CT):
    status, teks = kirim(method, path, body, token, auth_header, content_type)
    try:
        json.loads(teks)
        is_json = True
    except ValueError:
        is_json = False
    ok = status == expected and is_json
    if harus_memuat is not None and harus_memuat not in teks:
        ok = False
    hasil.append((kode, nama, expected, status, ok, ringkas(teks)))
    return status, teks


def cek(kode, nama, kondisi, detail):
    hasil.append((kode, nama, "OK", "OK" if kondisi else "BEDA", bool(kondisi), detail))


def b64url_decode(s):
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def b64url_encode(b):
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


# ============ A. REGISTER & LOGIN ============
A, B, C, D, E = ("/api/v1/auth", "/api/v1/db/products", "/api/v1/logs",
                 "/api/v1/advanced/products", "/api/v1/products")
V = "/api/v1/auth-val"  # endpoint demo validasi (Pertemuan 10)
TRX = D + "/transaction-demo"

uji("A1", "Register akun user biasa", 201, "POST", A + "/register",
    {"username": USER_NAME, "email": f"{USER_NAME}@stikom.ac.id", "password": USER_PASS})
uji("A2", "Register akun admin", 201, "POST", A + "/register",
    {"username": ADMIN_NAME, "email": f"{ADMIN_NAME}@stikom.ac.id", "password": ADMIN_PASS, "role": "admin"})
uji("A3", "Register duplikat (username sama)", 409, "POST", A + "/register",
    {"username": USER_NAME, "email": f"lain_{USER_NAME}@stikom.ac.id", "password": USER_PASS})
uji("A4", "Register password terlalu pendek", 422, "POST", A + "/register",
    {"username": f"x_{SUFFIX}", "email": f"x_{SUFFIX}@stikom.ac.id", "password": "123"})
uji("A5", "Register tanpa email", 422, "POST", A + "/register",
    {"username": f"y_{SUFFIX}", "password": USER_PASS})
uji("A6", "Register role tidak valid (superadmin)", 422, "POST", A + "/register",
    {"username": f"z_{SUFFIX}", "email": f"z_{SUFFIX}@stikom.ac.id", "password": USER_PASS, "role": "superadmin"})
uji("A7", "Register JSON cacat", 400, "POST", A + "/register", '{"username": "budi",')

s1, t1 = uji("A8", "Login user (kredensial benar)", 200, "POST", A + "/login",
             {"username": USER_NAME, "password": USER_PASS}, harus_memuat="access_token")
s2, t2 = uji("A9", "Login admin (kredensial benar)", 200, "POST", A + "/login",
             {"username": ADMIN_NAME, "password": ADMIN_PASS}, harus_memuat="access_token")
uji("A10", "Login password salah", 401, "POST", A + "/login", {"username": USER_NAME, "password": "SalahTotal1"})
uji("A11", "Login username tidak terdaftar", 401, "POST", A + "/login", {"username": f"hantu_{SUFFIX}", "password": "Password123"})
uji("A12", "Login tanpa password", 422, "POST", A + "/login", {"username": USER_NAME})

if s1 != 200 or s2 != 200:
    print("\n[GAGAL] Login akun uji gagal, pengujian dihentikan. Periksa server/database.")
    sys.exit(1)
TOKEN_USER = json.loads(t1)["access_token"]
TOKEN_ADMIN = json.loads(t2)["access_token"]

# ============ B. 401 UNAUTHORIZED ============
uji("B1", "GET profil tanpa token", 401, "GET", A + "/profile")
uji("B2", "GET produk MySQL tanpa token", 401, "GET", B)
uji("B3", "POST produk tanpa token", 401, "POST", B, {"name": "Kopi Susu", "price": 15000})
uji("B4", "DELETE log MongoDB tanpa token", 401, "DELETE", f"{C}/{DUMMY_ID}")
uji("B5", "Token rusak (abc.def.ghi)", 401, "GET", A + "/profile", auth_header="Bearer abc.def.ghi")

# token dimodifikasi: payload diubah role user -> admin, tanda tangan lama dipertahankan
head, payload, sig = TOKEN_USER.split(".")
klaim = json.loads(b64url_decode(payload))
klaim["role"] = "admin"
token_palsu = ".".join([head, b64url_encode(json.dumps(klaim, separators=(",", ":")).encode()), sig])
uji("B6", "Token dimodifikasi (role user diubah jadi admin)", 401, "GET", A + "/admin-only", token=token_palsu)

# token kedaluwarsa: ditandatangani kunci server yang sama tetapi exp sudah lewat
try:
    sys.path.insert(0, os.getcwd())
    import jwt as pyjwt
    from app.config import Config
    now = int(time.time())
    kedaluwarsa = pyjwt.encode(
        {"sub": "1", "role": "admin", "username": "uji", "type": "access", "fresh": False, "jti": secrets.token_hex(8),
         "iat": now - 7200, "nbf": now - 7200, "exp": now - 3600},
        Config.JWT_SECRET_KEY, algorithm="HS256")
    uji("B7", "Token kedaluwarsa (exp sudah lewat)", 401, "GET", A + "/profile", token=kedaluwarsa,
        harus_memuat="kedaluwarsa")
except ImportError as e:
    cek("B7", "Token kedaluwarsa (dilewati: PyJWT/Config tidak ditemukan)", False, str(e))
uji("B8", "Header Authorization tanpa kata Bearer", 401, "GET", A + "/profile", auth_header=f"Token {TOKEN_USER}")
uji("B9", "POST demo validasi tanpa token", 401, "POST", V + "/register",
    {"username": "budi_santoso", "email": "budi@stikom.ac.id", "password": "Password123"})

# ============ C. 403 FORBIDDEN (role user mencoba mutasi / endpoint admin) ============
uji("C1", "User akses endpoint admin-only", 403, "GET", A + "/admin-only", token=TOKEN_USER)
uji("C2", "User POST produk MySQL", 403, "POST", B, {"name": "Kopi Susu", "price": 15000}, token=TOKEN_USER)
uji("C3", "User PUT produk MySQL", 403, "PUT", B + "/1", {"price": 20000}, token=TOKEN_USER)
uji("C4", "User DELETE produk MySQL", 403, "DELETE", B + "/1", token=TOKEN_USER)
uji("C5", "User POST transaksi kategori-produk", 403, "POST", TRX,
    {"category_name": "Minuman", "product_name": "Teh Botol", "price": 5000}, token=TOKEN_USER)
uji("C6", "User POST log MongoDB", 403, "POST", C, {"user_id": "U1", "action": "TEST_ACTION"}, token=TOKEN_USER)
uji("C7", "User PUT log MongoDB", 403, "PUT", f"{C}/{DUMMY_ID}", {"action": "TEST_ACTION"}, token=TOKEN_USER)
uji("C8", "User DELETE log MongoDB", 403, "DELETE", f"{C}/{DUMMY_ID}", token=TOKEN_USER)
uji("C9", "User POST produk (in-memory)", 403, "POST", E, {"name": "Teh", "price": 5000}, token=TOKEN_USER)
uji("C10", "User baca audit log login", 403, "GET", A + "/audit-logs", token=TOKEN_USER)
uji("C11", "User POST demo validasi", 403, "POST", V + "/register",
    {"username": "budi_santoso", "email": "budi@stikom.ac.id", "password": "Password123"}, token=TOKEN_USER)
uji("C12", "User POST endpoint admin-only", 403, "POST", A + "/admin-only", token=TOKEN_USER)

# ============ D. OPERASI BACA DIIZINKAN UNTUK ROLE USER ============
s, t = uji("D1", "User GET profil (role user)", 200, "GET", A + "/profile", token=TOKEN_USER)
if s == 200 and json.loads(t)["data"]["role"] != "user":
    hasil[-1] = (*hasil[-1][:4], False, hasil[-1][5])
uji("D2", "User GET produk MySQL", 200, "GET", B, token=TOKEN_USER)
uji("D3", "User GET produk (paginasi)", 200, "GET", D, token=TOKEN_USER)
uji("D4", "User GET log MongoDB", 200, "GET", C, token=TOKEN_USER)
uji("D5", "User GET produk (in-memory)", 200, "GET", E, token=TOKEN_USER)
uji("D6", "User GET demo error (lolos autentikasi, error 500 simulasi)", 500, "GET", V + "/trigger-500-demo", token=TOKEN_USER)

# ============ E. ADMIN SUKSES MENJALANKAN CRUD ============
uji("E1", "Admin akses endpoint admin-only (GET)", 200, "GET", A + "/admin-only", token=TOKEN_ADMIN)
uji("E1b", "Admin akses endpoint admin-only (POST)", 200, "POST", A + "/admin-only", token=TOKEN_ADMIN)
s, t = uji("E2", "Admin POST produk MySQL", 201, "POST", B, {"name": "Kopi Susu", "price": 15000, "stock": 5}, token=TOKEN_ADMIN)
pid = json.loads(t)["data"]["id"] if s == 201 else 999999
uji("E3", "Admin PUT produk MySQL", 200, "PUT", f"{B}/{pid}", {"price": 17500}, token=TOKEN_ADMIN)
uji("E4", "Admin DELETE produk MySQL", 200, "DELETE", f"{B}/{pid}", token=TOKEN_ADMIN)
uji("E5", "Admin POST transaksi kategori-produk", 201, "POST", TRX,
    {"category_name": "Minuman", "product_name": "Teh Botol", "price": 5000}, token=TOKEN_ADMIN)
s, t = uji("E6", "Admin POST log MongoDB", 201, "POST", C,
           {"user_id": ADMIN_NAME, "action": "UJI_KEAMANAN", "metadata": {"sumber": "uji_keamanan.py"}}, token=TOKEN_ADMIN)
lid = json.loads(t)["data"]["_id"] if s == 201 else DUMMY_ID
uji("E7", "Admin PUT log MongoDB", 200, "PUT", f"{C}/{lid}", {"action": "UJI_KEAMANAN_OK"}, token=TOKEN_ADMIN)
uji("E8", "Admin DELETE log MongoDB", 200, "DELETE", f"{C}/{lid}", token=TOKEN_ADMIN)
uji("E9", "Admin POST produk (in-memory)", 201, "POST", E, {"name": "Teh", "price": 5000}, token=TOKEN_ADMIN)
uji("E10", "Admin kirim data tidak valid (validasi tetap aktif)", 422, "POST", B,
    {"name": "12345", "price": "abc"}, token=TOKEN_ADMIN)
uji("E10b", "Admin POST demo validasi (data valid)", 201, "POST", V + "/register",
    {"username": "budi_santoso", "email": "budi@stikom.ac.id", "password": "Password123"}, token=TOKEN_ADMIN)
s, t = uji("E11", "Admin baca audit log login (MongoDB)", 200, "GET", A + "/audit-logs", token=TOKEN_ADMIN,
           harus_memuat="LOGIN_FAILED")
if s == 200 and "LOGIN_SUCCESS" not in t:
    hasil[-1] = (*hasil[-1][:4], False, "audit tidak memuat LOGIN_SUCCESS")

# ============ F. ISI TOKEN JWT ============
isi = json.loads(b64url_decode(TOKEN_USER.split(".")[1]))
cek("F1", "Payload JWT memuat sub, role, username, exp",
    all(k in isi for k in ("sub", "role", "username", "exp")), "klaim: " + ", ".join(sorted(isi)))
cek("F2", "Payload JWT tidak memuat password", "password" not in json.dumps(isi).lower(), "payload hanya identitas + role")

# ============ LAPORAN ============
baris = ["| Kode | Skenario | Harapan | Hasil | Status | Cuplikan respons |", "|---|---|---|---|---|---|"]
for kode, nama, exp, got, ok, cuplikan in hasil:
    cup = str(cuplikan).replace("|", "/")
    baris.append(f"| {kode} | {nama} | {exp} | {got} | {'LULUS' if ok else 'GAGAL'} | `{cup}` |")
lulus = sum(1 for h in hasil if h[4])
ringkasan = f"\nTOTAL: {lulus}/{len(hasil)} skenario lulus  (server: {BASE})"
print("\n".join(baris) + ringkasan)
os.makedirs("docs", exist_ok=True)
with open(os.path.join("docs", "hasil_uji_keamanan.md"), "w", encoding="utf-8") as f:
    f.write("# Hasil Pengujian Matriks Keamanan\n\n" + "\n".join(baris) + "\n" + ringkasan + "\n")
print("\nTersimpan di docs/hasil_uji_keamanan.md")
sys.exit(0 if lulus == len(hasil) else 1)

# Tugas Terstruktur 7 — Pengamanan Backend dengan JWT & RBAC (Flask + MySQL + MongoDB)

Mata Kuliah: Dasar Pemrograman Backend (KK112105) — STIKOM PGRI Banyuwangi
Nama / NIM / Kelas: **[isi nama, NIM, dan kelas]**

Lanjutan Tugas Terstruktur 6 (validasi Marshmallow, global error handler, logging). Tambahan pada tugas ini:

1. **Register & Login persisten**: tabel `users` di MySQL, password di-hash satu arah (PBKDF2-SHA256 + salt), validasi Marshmallow, login menerbitkan **JWT access_token** dengan klaim `role`.
2. **RBAC lintas modul**: `@jwt_required()` + `@role_required('admin')` pada seluruh operasi mutasi (POST/PUT/DELETE) di modul MySQL dan MongoDB; operasi baca (GET) untuk role `user` dan `admin`.
3. **Audit log autentikasi**: setiap login berhasil/gagal dan registrasi dicatat ke koleksi MongoDB `auth_audit_logs` (password tidak pernah dicatat).
4. **Matriks pengujian keamanan**: 401 (tanpa token, token rusak, kedaluwarsa), 403 (user ke endpoint admin), 200/201 (admin CRUD).

## Struktur proyek
```
backend-tugas11-app/
├── app/
│   ├── __init__.py             # factory, JWTManager, error loader JWT, logging
│   ├── config.py               # MySQL, MongoDB, JWT_SECRET_KEY & masa berlaku token
│   ├── models/user_model.py    # [BARU] tabel users + hashing password
│   ├── schemas/user_schema.py  # UserRegisterSchema & [BARU] UserLoginSchema
│   ├── routes/
│   │   ├── auth_jwt_routes.py  # [BARU] register, login, profile, admin-only, audit-logs, role_required
│   │   ├── product_db_routes.py, advanced_routes.py, mongo_log_routes.py, product_routes.py  # [UPDATE] diproteksi JWT/RBAC
│   │   └── validation_routes.py  # [UPDATE] demo validasi (diproteksi)
│   └── utils/
│       ├── audit.py            # [BARU] catat_audit() ke MongoDB
│       ├── mongo_client.py     # [BARU] koneksi & koleksi MongoDB bersama
│       └── error_handlers.py, request_helper.py
├── uji_keamanan.py             # [BARU] pengujian matriks keamanan otomatis (54 skenario)
├── cek_koneksi.py, run.py, requirements.txt, .env.example
└── docs/screenshots/           # bukti pengujian
```

## Cara menjalankan
```bash
python -m venv venv
source venv/Scripts/activate      # Git Bash (PowerShell: venv\Scripts\activate)
pip install -r requirements.txt
cp .env.example .env              # lalu ganti JWT_SECRET_KEY dengan kunci acak >= 32 karakter
python cek_koneksi.py
python run.py                     # http://127.0.0.1:5000
```
Kunci acak: `python -c "import secrets; print(secrets.token_hex(32))"`. File `.env` tidak ikut ke GitHub (`.gitignore`).

## Endpoint autentikasi — `/api/v1/auth`
| Method | URI | Akses | Keterangan |
|---|---|---|---|
| POST | `/register` | Publik | 201 sukses, 409 duplikat, 422 validasi, 400 JSON cacat |
| POST | `/login` | Publik | 200 + `access_token`, 401 kredensial salah, 422 validasi |
| GET | `/profile` | Login | identitas dari klaim token |
| GET, POST | `/admin-only` | Admin | contoh endpoint khusus admin |
| GET | `/audit-logs` | Admin | 20 riwayat login/registrasi terbaru dari MongoDB |

Header untuk endpoint terproteksi: `Authorization: Bearer <access_token>`.

## Matriks akses (RBAC)
| Endpoint | GET | POST | PUT | DELETE |
|---|---|---|---|---|
| `/api/v1/db/products` (MySQL) | user, admin | admin | admin | admin |
| `/api/v1/advanced/products` (MySQL transaksi) | user, admin | admin | - | - |
| `/api/v1/logs` (MongoDB) | user, admin | admin | admin | admin |
| `/api/v1/products` (in-memory) | user, admin | admin | - | - |
| `/api/v1/auth/register`, `/login` | - | publik | - | - |
| `/api/v1/auth-val/*` (demo validasi) | user, admin | admin | - | - |

Semua endpoint selain `/auth/register` dan `/auth/login` wajib token; semua mutasi (POST/PUT/DELETE) wajib role admin.

Urutan pengecekan: token (401) → peran (403) → validasi isi data (400/422) → keberadaan data (404).

## Format galat keamanan (JSON seragam)
| Kode | Pemicu | Contoh pesan |
|---|---|---|
| 401 | Token tidak ada | `Token otorisasi diperlukan: Missing Authorization Header` |
| 401 | Token rusak / tanda tangan salah | `Token JWT tidak valid: Signature verification failed` |
| 401 | Token kedaluwarsa | `Token JWT telah kedaluwarsa, silakan login ulang` |
| 401 | Login gagal | `Kredensial username atau password salah` (sama untuk username salah/password salah) |
| 403 | Role tidak cukup | `Akses ditolak: Memerlukan hak akses ['admin']` |

## Catatan keamanan
- **Register role admin terbuka** sesuai skenario modul (`"role": "admin"` pada body). Pada sistem nyata, pembuatan admin sebaiknya hanya lewat admin lain atau proses internal.
- Payload JWT hanya di-encode (Base64URL), **bukan** dienkripsi: tidak ada password di dalamnya.
- Role dibaca dari klaim token, sehingga perubahan role akun baru berlaku setelah login ulang / token lama kedaluwarsa (bawaan 2 jam).
- Frontend yang memanggil endpoint GET kini harus login dan mengirim header `Authorization`.

## Pengujian
### Otomatis
Jalankan server, lalu di terminal lain: `python uji_keamanan.py` (hasil di `docs/hasil_uji_keamanan.md`, 54 skenario).

### Manual (Postman / Thunder Client) + bukti
Nomor sama dengan Bab 3 laporan. Simpan screenshot ke `docs/screenshots/` dengan nama pada kolom Bukti.

| No | Skenario | Request | Harapan | Bukti |
|---|---|---|---|---|
| 3.1 | Register user | POST `/api/v1/auth/register` `{"username":"mhs_stikom","email":"mhs@stikom.ac.id","password":"Password123"}` | 201, role "user" | ![3.1](docs/screenshots/01-register-user.png) |
| 3.2 | Register admin | POST `/api/v1/auth/register` `{"username":"admin_bwi","email":"admin@stikom.ac.id","password":"Admin123!","role":"admin"}` | 201 | ![3.2](docs/screenshots/02-register-admin.png) |
| 3.3 | Login user | POST `/api/v1/auth/login` `{"username":"mhs_stikom","password":"Password123"}` | 200 + token | ![3.3](docs/screenshots/03-login-user.png) |
| 3.4 | Login admin | POST `/api/v1/auth/login` `{"username":"admin_bwi","password":"Admin123!"}` | 200 + token | ![3.4](docs/screenshots/04-login-admin.png) |
| 3.5 | Login gagal | POST `/api/v1/auth/login` `{"username":"mhs_stikom","password":"salah"}` | 401 | ![3.5](docs/screenshots/05-login-gagal.png) |
| 3.6 | Tanpa token | GET `/api/v1/db/products` (tanpa header) | 401 | ![3.6](docs/screenshots/06-tanpa-token.png) |
| 3.7 | Token rusak | GET `/api/v1/auth/profile` header `Bearer abc.def.ghi` | 401 | ![3.7](docs/screenshots/07-token-rusak.png) |
| 3.8 | Token kedaluwarsa | set `JWT_EXPIRES_SECONDS=10`, login, tunggu 15 detik, GET `/api/v1/auth/profile` | 401 kedaluwarsa | ![3.8](docs/screenshots/08-token-kedaluwarsa.png) |
| 3.9 | User ke endpoint admin | GET `/api/v1/auth/admin-only` token user | 403 | ![3.9](docs/screenshots/09-user-admin-only.png) |
| 3.10 | User POST produk | POST `/api/v1/db/products` token user | 403 | ![3.10](docs/screenshots/10-user-post.png) |
| 3.11 | User DELETE produk | DELETE `/api/v1/db/products/1` token user | 403 | ![3.11](docs/screenshots/11-user-delete.png) |
| 3.12 | User boleh baca | GET `/api/v1/db/products` token user | 200 | ![3.12](docs/screenshots/12-user-get.png) |
| 3.13 | Admin ke endpoint admin | GET `/api/v1/auth/admin-only` token admin | 200 | ![3.13](docs/screenshots/13-admin-admin-only.png) |
| 3.14 | Admin POST produk | POST `/api/v1/db/products` `{"name":"Kopi Susu","price":15000}` token admin | 201 | ![3.14](docs/screenshots/14-admin-post.png) |
| 3.15 | Admin PUT produk | PUT `/api/v1/db/products/<id>` `{"price":17500}` token admin | 200 | ![3.15](docs/screenshots/15-admin-put.png) |
| 3.16 | Admin DELETE produk | DELETE `/api/v1/db/products/<id>` token admin | 200 | ![3.16](docs/screenshots/16-admin-delete.png) |
| 3.17 | Admin POST log MongoDB | POST `/api/v1/logs` `{"user_id":"ADM-01","action":"UJI_KEAMANAN"}` token admin | 201 | ![3.17](docs/screenshots/17-admin-log.png) |
| 3.18 | Audit login | GET `/api/v1/auth/audit-logs` token admin | 200, ada LOGIN_SUCCESS & LOGIN_FAILED | ![3.18](docs/screenshots/18-audit-api.png) |
| 3.19 | Tabel users | phpMyAdmin: tabel `users` | kolom `password_hash` berisi hash | ![3.19](docs/screenshots/19-tabel-users.png) |
| 3.20 | Koleksi audit | Compass: `auth_audit_logs` | dokumen LOGIN_SUCCESS/LOGIN_FAILED | ![3.20](docs/screenshots/20-mongo-audit.png) |
| 3.21 | Pengujian otomatis | `python uji_keamanan.py` | 54 dari 54 LULUS | ![3.21](docs/screenshots/21-uji-otomatis.png) |

Di Postman/Thunder Client, token dimasukkan lewat tab **Auth → Bearer** (atau header `Authorization: Bearer <token>`).

## Repositori
GitHub: **[tempel link repositori di sini]**

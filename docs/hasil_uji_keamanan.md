# Hasil Pengujian Matriks Keamanan

| Kode | Skenario | Harapan | Hasil | Status | Cuplikan respons |
|---|---|---|---|---|---|
| A1 | Register akun user biasa | 201 | 201 | LULUS | `{"data": {"email": "mhs_ae08be@stikom.ac.id", "id": 3, "role": "user", "username": "mhs_ae08be"}, "messag...` |
| A2 | Register akun admin | 201 | 201 | LULUS | `{"data": {"email": "adm_ae08be@stikom.ac.id", "id": 4, "role": "admin", "username": "adm_ae08be"}, "messa...` |
| A3 | Register duplikat (username sama) | 409 | 409 | LULUS | `{"message": "Username atau email sudah terdaftar", "status": "fail"}` |
| A4 | Register password terlalu pendek | 422 | 422 | LULUS | `{"code": 422, "errors": {"password": ["Password minimal harus 8 karakter."]}, "message": "Validasi data i...` |
| A5 | Register tanpa email | 422 | 422 | LULUS | `{"code": 422, "errors": {"email": ["Field email wajib diisi."]}, "message": "Validasi data input gagal", ...` |
| A6 | Register role tidak valid (superadmin) | 422 | 422 | LULUS | `{"code": 422, "errors": {"role": ["Role hanya diperbolehkan 'user' atau 'admin'."]}, "message": "Validasi...` |
| A7 | Register JSON cacat | 400 | 400 | LULUS | `{"code": 400, "message": "Sintaksis JSON pada request body rusak atau kosong", "status": "fail"}` |
| A8 | Login user (kredensial benar) | 200 | 200 | LULUS | `{"access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc5NjYwOTMwMywianRpIj...` |
| A9 | Login admin (kredensial benar) | 200 | 200 | LULUS | `{"access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJmcmVzaCI6ZmFsc2UsImlhdCI6MTc5NjYwOTMwNSwianRpIj...` |
| A10 | Login password salah | 401 | 401 | LULUS | `{"code": 401, "message": "Kredensial username atau password salah", "status": "fail"}` |
| A11 | Login username tidak terdaftar | 401 | 401 | LULUS | `{"code": 401, "message": "Kredensial username atau password salah", "status": "fail"}` |
| A12 | Login tanpa password | 422 | 422 | LULUS | `{"code": 422, "errors": {"password": ["Field password wajib diisi."]}, "message": "Validasi data input ga...` |
| B1 | GET profil tanpa token | 401 | 401 | LULUS | `{"code": 401, "message": "Token otorisasi diperlukan: Missing Authorization Header", "status": "fail"}` |
| B2 | GET produk MySQL tanpa token | 401 | 401 | LULUS | `{"code": 401, "message": "Token otorisasi diperlukan: Missing Authorization Header", "status": "fail"}` |
| B3 | POST produk tanpa token | 401 | 401 | LULUS | `{"code": 401, "message": "Token otorisasi diperlukan: Missing Authorization Header", "status": "fail"}` |
| B4 | DELETE log MongoDB tanpa token | 401 | 401 | LULUS | `{"code": 401, "message": "Token otorisasi diperlukan: Missing Authorization Header", "status": "fail"}` |
| B5 | Token rusak (abc.def.ghi) | 401 | 401 | LULUS | `{"code": 401, "message": "Token JWT tidak valid: Invalid header string: 'utf-8' codec can't decode byte 0...` |
| B6 | Token dimodifikasi (role user diubah jadi admin) | 401 | 401 | LULUS | `{"code": 401, "message": "Token JWT tidak valid: Signature verification failed", "status": "fail"}` |
| B7 | Token kedaluwarsa (exp sudah lewat) | 401 | 401 | LULUS | `{"code": 401, "message": "Token JWT telah kedaluwarsa, silakan login ulang", "status": "fail"}` |
| B8 | Header Authorization tanpa kata Bearer | 401 | 401 | LULUS | `{"code": 401, "message": "Token otorisasi diperlukan: Missing 'Bearer' type in 'Authorization' header. Ex...` |
| B9 | POST demo validasi tanpa token | 401 | 401 | LULUS | `{"code": 401, "message": "Token otorisasi diperlukan: Missing Authorization Header", "status": "fail"}` |
| C1 | User akses endpoint admin-only | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C2 | User POST produk MySQL | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C3 | User PUT produk MySQL | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C4 | User DELETE produk MySQL | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C5 | User POST transaksi kategori-produk | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C6 | User POST log MongoDB | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C7 | User PUT log MongoDB | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C8 | User DELETE log MongoDB | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C9 | User POST produk (in-memory) | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C10 | User baca audit log login | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C11 | User POST demo validasi | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| C12 | User POST endpoint admin-only | 403 | 403 | LULUS | `{"code": 403, "message": "Akses ditolak: Memerlukan hak akses ['admin']", "status": "fail"}` |
| D1 | User GET profil (role user) | 200 | 200 | LULUS | `{"data": {"role": "user", "user_id": "3", "username": "mhs_ae08be"}, "status": "success"}` |
| D2 | User GET produk MySQL | 200 | 200 | LULUS | `{"data": [{"id": 4, "name": "Kopi Susu", "price": 15000.0, "stock": 0}], "status": "success"}` |
| D3 | User GET produk (paginasi) | 200 | 200 | LULUS | `{"data": [{"category": "Elektronik", "id": 1, "name": "Laptop Asus", "price": 15.0}, {"category": "Audio"...` |
| D4 | User GET log MongoDB | 200 | 200 | LULUS | `{"data": [{"_id": "6b0b1068232fee97a08fbf05", "action": "SYSTEM_BACKUP", "metadata": {"duration_sec": 14....` |
| D5 | User GET produk (in-memory) | 200 | 200 | LULUS | `{"data": [{"id": 1, "name": "Laptop Pro", "price": 15000000}, {"id": 2, "name": "Mechanical Keyboard", "p...` |
| D6 | User GET demo error (lolos autentikasi, error 500 simulasi) | 500 | 500 | LULUS | `{"code": 500, "message": "Terjadi kesalahan internal pada server. Silakan hubungi administrator.", "statu...` |
| E1 | Admin akses endpoint admin-only (GET) | 200 | 200 | LULUS | `{"message": "Selamat datang di Panel Kontrol Administrator", "status": "success"}` |
| E1b | Admin akses endpoint admin-only (POST) | 200 | 200 | LULUS | `{"message": "Selamat datang di Panel Kontrol Administrator", "status": "success"}` |
| E2 | Admin POST produk MySQL | 201 | 201 | LULUS | `{"data": {"id": 5, "name": "Kopi Susu", "price": 15000.0, "stock": 5}, "message": "Produk tersimpan di DB...` |
| E3 | Admin PUT produk MySQL | 200 | 200 | LULUS | `{"data": {"id": 5, "name": "Kopi Susu", "price": 17500.0, "stock": 5}, "message": "Produk berhasil diperb...` |
| E4 | Admin DELETE produk MySQL | 200 | 200 | LULUS | `{"message": "Produk berhasil dihapus dari DB", "status": "success"}` |
| E5 | Admin POST transaksi kategori-produk | 201 | 201 | LULUS | `{"data": {"category": "Minuman", "id": 7, "name": "Teh Botol", "price": 5000.0}, "message": "Transaksi be...` |
| E6 | Admin POST log MongoDB | 201 | 201 | LULUS | `{"data": {"_id": "6b161521df70998b693c33a3", "action": "UJI_KEAMANAN", "metadata": {"sumber": "uji_keaman...` |
| E7 | Admin PUT log MongoDB | 200 | 200 | LULUS | `{"message": "Dokumen log berhasil diperbarui", "status": "success"}` |
| E8 | Admin DELETE log MongoDB | 200 | 200 | LULUS | `{"message": "Dokumen log berhasil dihapus", "status": "success"}` |
| E9 | Admin POST produk (in-memory) | 201 | 201 | LULUS | `{"data": {"id": 3, "name": "Teh", "price": 5000}, "status": "success"}` |
| E10 | Admin kirim data tidak valid (validasi tetap aktif) | 422 | 422 | LULUS | `{"code": 422, "errors": {"name": ["Nama produk tidak boleh hanya berisi angka."], "price": ["Field price ...` |
| E10b | Admin POST demo validasi (data valid) | 201 | 201 | LULUS | `{"data": {"email": "budi@stikom.ac.id", "role": "user", "username": "budi_santoso"}, "message": "Data reg...` |
| E11 | Admin baca audit log login (MongoDB) | 200 | 200 | LULUS | `{"data": [{"_id": "6b16151bdf70998b693c33a1", "event": "LOGIN_FAILED", "ip": "127.0.0.1", "reason": "User...` |
| F1 | Payload JWT memuat sub, role, username, exp | OK | OK | LULUS | `klaim: csrf, exp, fresh, iat, jti, nbf, role, sub, type, username` |
| F2 | Payload JWT tidak memuat password | OK | OK | LULUS | `payload hanya identitas + role` |

TOTAL: 54/54 skenario lulus  (server: http://127.0.0.1:5000)

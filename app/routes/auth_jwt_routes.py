from functools import wraps

from flask import Blueprint, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity, get_jwt
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.models.user_model import db, User
from app.schemas.user_schema import UserRegisterSchema, UserLoginSchema
from app.utils.audit import catat_audit
from app.utils.mongo_client import audit_collection
from app.utils.request_helper import get_json_object

auth_bp = Blueprint('auth_jwt', __name__, url_prefix='/api/v1/auth')
register_schema = UserRegisterSchema()
login_schema = UserLoginSchema()


# Custom Decorator Multi-Role: Role-Based Access Control (RBAC)
# Urutan pemakaian: @route -> @jwt_required() -> @role_required('admin')
def role_required(*allowed_roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            claims = get_jwt()
            user_role = claims.get("role")
            if user_role not in allowed_roles:
                return jsonify({
                    "status": "fail",
                    "code": 403,
                    "message": f"Akses ditolak: Memerlukan hak akses {list(allowed_roles)}"
                }), 403
            return fn(*args, **kwargs)
        return wrapper
    return decorator


# 1. REGISTER: Pendaftaran akun baru ke MySQL (divalidasi Marshmallow, password di-hash)
@auth_bp.route('/register', methods=['POST'])
def register():
    # 400 jika JSON cacat, 422 jika isi melanggar skema (ditangani Global Error Handler)
    valid_data = register_schema.load(get_json_object())

    # Cek duplikasi username atau email
    if User.query.filter(
        (User.username == valid_data['username']) | (User.email == valid_data['email'])
    ).first():
        return jsonify({"status": "fail", "message": "Username atau email sudah terdaftar"}), 409

    try:
        new_user = User(
            username=valid_data['username'],
            email=valid_data['email'],
            role=valid_data['role']
        )
        new_user.set_password(valid_data['password'])  # Hashing kriptografi satu arah
        db.session.add(new_user)
        db.session.commit()
    except IntegrityError:
        db.session.rollback()  # balapan dua request dengan username/email sama
        return jsonify({"status": "fail", "message": "Username atau email sudah terdaftar"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        raise  # -> Global Error Handler: 500 aman + tercatat di log

    catat_audit("REGISTER_SUCCESS", username=new_user.username, user_id=new_user.id, role=new_user.role)
    return jsonify({
        "status": "success",
        "message": "Registrasi akun berhasil",
        "data": new_user.to_dict()
    }), 201


# 2. LOGIN: Verifikasi kredensial & penerbitan JWT Bearer Token (aktivitas dicatat ke MongoDB)
@auth_bp.route('/login', methods=['POST'])
def login():
    valid_data = login_schema.load(get_json_object())

    user = User.query.filter_by(username=valid_data['username']).first()
    if not user or not user.check_password(valid_data['password']):
        catat_audit(
            "LOGIN_FAILED", username=valid_data['username'], success=False,
            reason="Username tidak terdaftar" if not user else "Password salah"
        )
        # Pesan sama untuk kedua kasus agar penyerang tidak bisa menebak username yang valid
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": "Kredensial username atau password salah"
        }), 401

    # Sematkan klaim peran (role) dan username ke dalam Payload JWT (BUKAN password)
    additional_claims = {"username": user.username, "role": user.role}
    access_token = create_access_token(
        identity=str(user.id),
        additional_claims=additional_claims
    )

    catat_audit("LOGIN_SUCCESS", username=user.username, user_id=user.id, role=user.role)
    return jsonify({
        "status": "success",
        "message": "Login berhasil",
        "access_token": access_token,
        "token_type": "Bearer",
        "user": user.to_dict()
    }), 200


# 3. PROFILE: Endpoint terproteksi untuk semua pengguna terautentikasi (user & admin)
@auth_bp.route('/profile', methods=['GET'])
@jwt_required()
def user_profile():
    user_id = get_jwt_identity()
    claims = get_jwt()
    return jsonify({
        "status": "success",
        "data": {
            "user_id": user_id,
            "username": claims.get("username"),
            "role": claims.get("role")
        }
    }), 200


# 4. ADMIN PANEL: Endpoint terproteksi khusus role 'admin'
@auth_bp.route('/admin-only', methods=['GET', 'POST'])
@jwt_required()
@role_required('admin')
def admin_dashboard():
    return jsonify({
        "status": "success",
        "message": "Selamat datang di Panel Kontrol Administrator"
    }), 200


# 5. AUDIT LOG: Riwayat login berhasil/gagal dari MongoDB (khusus admin)
@auth_bp.route('/audit-logs', methods=['GET'])
@jwt_required()
@role_required('admin')
def auth_audit_logs():
    logs = list(audit_collection.find().sort("timestamp", -1).limit(20))
    for item in logs:
        item['_id'] = str(item['_id'])
    return jsonify({"status": "success", "total": len(logs), "data": logs}), 200

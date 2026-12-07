import os
import logging
from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from sqlalchemy.exc import SQLAlchemyError
from pymongo.errors import PyMongoError
from app.config import Config
from app.models.product_model import db, Product
from app.models.category_product_models import Category, ProductItem
from app.models.user_model import User  # [BARU Pertemuan 11] agar tabel users ikut dibuat
from app.routes.product_routes import product_bp
from app.routes.product_db_routes import product_db_bp
from app.routes.advanced_routes import advanced_bp
from app.routes.mongo_log_routes import mongo_bp, client as mongo_client
from app.routes.validation_routes import val_bp
from app.routes.auth_jwt_routes import auth_bp  # [BARU Pertemuan 11]
from app.utils.error_handlers import register_error_handlers

# Folder logs/ selalu dibuat di root proyek (di samping run.py), apa pun folder kerjanya
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(BASE_DIR, "logs")

jwt = JWTManager()


def configure_logging():
    os.makedirs(LOG_DIR, exist_ok=True)
    root = logging.getLogger()
    if root.handlers:  # cegah handler ganda jika create_app() terpanggil lebih dari sekali
        return
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.FileHandler(os.path.join(LOG_DIR, "app_error.log"), encoding="utf-8"),
            logging.StreamHandler()
        ]
    )


# Custom error loaders agar galat token JWT tetap berbentuk JSON seragam (401)
def register_jwt_callbacks(jwt_manager):
    @jwt_manager.unauthorized_loader
    def missing_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token otorisasi diperlukan: {reason}"
        }), 401

    @jwt_manager.invalid_token_loader
    def invalid_token_callback(reason):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": f"Token JWT tidak valid: {reason}"
        }), 401

    @jwt_manager.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            "status": "fail",
            "code": 401,
            "message": "Token JWT telah kedaluwarsa, silakan login ulang"
        }), 401


def create_app():
    configure_logging()
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)  # Mengizinkan request HTTP lintas-port dari Frontend (Live Server)

    # Kunci HMAC yang terlalu pendek mudah ditebak: tolak sejak awal (OWASP: minimal 32 karakter)
    if len(app.config["JWT_SECRET_KEY"]) < 32:
        raise RuntimeError("JWT_SECRET_KEY terlalu pendek. Gunakan minimal 32 karakter (isi di file .env).")

    db.init_app(app)
    jwt.init_app(app)
    register_jwt_callbacks(jwt)

    # Registrasi seluruh Blueprint (Pertemuan 4, 6, 7, 9, 10, dan 11)
    app.register_blueprint(product_bp)
    app.register_blueprint(product_db_bp)
    app.register_blueprint(advanced_bp)
    app.register_blueprint(mongo_bp)
    app.register_blueprint(val_bp)
    app.register_blueprint(auth_bp)

    # Aktifkan Global Error Handlers (400, 404, 405, 422, 500) secara terpusat
    register_error_handlers(app)

    # --- MySQL: buat tabel (termasuk users). Jika gagal, tampilkan pesan jelas ---
    with app.app_context():
        try:
            db.create_all()
            print("[OK] MySQL terhubung, tabel siap (termasuk tabel users).")
        except SQLAlchemyError as e:
            print("[GAGAL] MySQL tidak bisa diakses. Pastikan MySQL (XAMPP/Laragon) aktif "
                  "dan database sudah dibuat.")
            print("        Detail:", str(e).splitlines()[0][:150])

    # --- MongoDB: koneksi bersifat lazy, jadi di-ping manual agar error langsung terlihat ---
    try:
        mongo_client.admin.command("ping")
        print("[OK] MongoDB terhubung.")
    except PyMongoError as e:
        print("[GAGAL] MongoDB tidak bisa diakses. Pastikan service MongoDB berjalan di port 27017.")
        print("        Detail:", str(e).splitlines()[0][:150])

    return app

import logging
import traceback
import datetime
from flask import jsonify, request
from marshmallow import ValidationError
from pymongo.errors import PyMongoError
from werkzeug.exceptions import HTTPException

logger = logging.getLogger("backend_error_logger")


def _catat_ke_mongodb(error):
    """[Nilai tambah] Simpan galat 500 ke koleksi MongoDB error_logs.
    Dibungkus try/except agar kegagalan pencatatan tidak menimbulkan error baru."""
    try:
        from app.routes.mongo_log_routes import error_collection  # import lokal: hindari circular import
        error_collection.insert_one({
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "method": request.method,
            "path": request.path,
            "error_type": type(error).__name__,
            "error_message": str(error),
            "traceback": traceback.format_exc(),
        })
    except PyMongoError:
        logger.warning("Gagal menyimpan audit galat ke MongoDB (MongoDB tidak dapat diakses).")


def register_error_handlers(app):
    @app.errorhandler(ValidationError)
    def validation_error_handler(error):
        # 422: JSON valid, tetapi isinya melanggar skema Marshmallow. Rincian per field.
        return jsonify({
            "status": "fail",
            "code": 422,
            "message": "Validasi data input gagal",
            "errors": error.messages
        }), 422

    @app.errorhandler(400)
    def bad_request_handler(error):
        return jsonify({
            "status": "fail",
            "code": 400,
            "message": getattr(error, "description", "Permintaan tidak valid atau format JSON rusak")
        }), 400

    @app.errorhandler(404)
    def not_found_handler(error):
        return jsonify({
            "status": "error",
            "code": 404,
            "message": f"Endpoint URI '{request.path}' tidak ditemukan pada server"
        }), 404

    @app.errorhandler(405)
    def method_not_allowed_handler(error):
        return jsonify({
            "status": "error",
            "code": 405,
            "message": f"Metode HTTP '{request.method}' tidak diizinkan untuk endpoint '{request.path}'"
        }), 405

    @app.errorhandler(Exception)
    def unhandled_exception_handler(error):
        # HTTPException lain (misal 401/403/415): pertahankan kode statusnya
        if isinstance(error, HTTPException):
            return jsonify({
                "status": "error",
                "code": error.code,
                "message": error.description
            }), error.code

        # 1) Catat stack trace lengkap ke logs/app_error.log (+ terminal)
        logger.exception(f"Unhandled Server Error pada {request.method} {request.path}: {str(error)}")
        # 2) Catat juga ke koleksi MongoDB error_logs
        _catat_ke_mongodb(error)

        # Respons aman tanpa membocorkan detail internal kepada klien
        return jsonify({
            "status": "error",
            "code": 500,
            "message": "Terjadi kesalahan internal pada server. Silakan hubungi administrator."
        }), 500

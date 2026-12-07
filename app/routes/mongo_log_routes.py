from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.routes.auth_jwt_routes import role_required
from pymongo.errors import PyMongoError
from bson import ObjectId
from bson.errors import InvalidId
from app.schemas.log_schema import LogCreateSchema, LogUpdateSchema
from app.utils.request_helper import get_json_object
import datetime

mongo_bp = Blueprint('mongo_logs', __name__, url_prefix='/api/v1/logs')

# Koneksi & koleksi MongoDB dipusatkan di app/utils/mongo_client.py (dipakai bersama modul audit)
from app.utils.mongo_client import client, db, log_collection, error_collection  # noqa: F401

create_schema = LogCreateSchema()
update_schema = LogUpdateSchema()


def _parse_object_id(log_id):
    """Ubah string menjadi ObjectId; format salah -> 400 (ditangani Global Error Handler)."""
    try:
        return ObjectId(log_id)
    except (InvalidId, TypeError):
        from werkzeug.exceptions import BadRequest
        raise BadRequest("Format ObjectId tidak valid (harus 24 karakter hex)")


# 1. READ ALL: Menampilkan maksimal 20 dokumen log terbaru
@mongo_bp.route('', methods=['GET'])
@jwt_required()
def get_all_logs():
    try:
        logs = list(log_collection.find().sort("timestamp", -1).limit(20))
        for log in logs:
            log['_id'] = str(log['_id'])  # Serialisasi BSON ObjectId ke String
        return jsonify({"status": "success", "total": len(logs), "data": logs}), 200
    except PyMongoError as e:
        return jsonify({"status": "error", "message": f"Gagal mengakses MongoDB: {str(e)}"}), 500


# 2. READ ONE: Mengambil detail satu dokumen log berdasarkan ObjectId
@mongo_bp.route('/<string:log_id>', methods=['GET'])
@jwt_required()
def get_log_by_id(log_id):
    oid = _parse_object_id(log_id)
    log = log_collection.find_one({"_id": oid})
    if not log:
        return jsonify({"status": "fail", "message": "Dokumen log tidak ditemukan"}), 404
    log['_id'] = str(log['_id'])
    return jsonify({"status": "success", "data": log}), 200


# 3. CREATE: Menyimpan dokumen baru (divalidasi Marshmallow)
@mongo_bp.route('', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_log():
    data = create_schema.load(get_json_object())  # 400 / 422 ditangani Global Error Handler

    log_document = {
        "user_id": data["user_id"],
        "action": data["action"],
        "metadata": data["metadata"],  # Embedded Document fleksibel
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat()
    }
    result = log_collection.insert_one(log_document)
    log_document['_id'] = str(result.inserted_id)
    return jsonify({
        "status": "success",
        "message": "Log aktivitas tersimpan",
        "data": log_document
    }), 201


# 4. UPDATE: Memperbarui field tertentu menggunakan operator $set (divalidasi Marshmallow)
@mongo_bp.route('/<string:log_id>', methods=['PUT'])
@jwt_required()
@role_required('admin')
def update_log(log_id):
    oid = _parse_object_id(log_id)
    update_fields = update_schema.load(get_json_object())
    update_fields["updated_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    res = log_collection.update_one({"_id": oid}, {"$set": update_fields})
    if res.matched_count == 0:
        return jsonify({"status": "fail", "message": "Dokumen log tidak ditemukan"}), 404
    return jsonify({"status": "success", "message": "Dokumen log berhasil diperbarui"}), 200


# 5. DELETE: Menghapus dokumen berdasarkan ObjectId
@mongo_bp.route('/<string:log_id>', methods=['DELETE'])
@jwt_required()
@role_required('admin')
def delete_log(log_id):
    oid = _parse_object_id(log_id)
    res = log_collection.delete_one({"_id": oid})
    if res.deleted_count == 0:
        return jsonify({"status": "fail", "message": "Dokumen log tidak ditemukan"}), 404
    return jsonify({"status": "success", "message": "Dokumen log berhasil dihapus"}), 200

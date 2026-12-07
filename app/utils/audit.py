import datetime
import logging
from flask import request
from pymongo.errors import PyMongoError
from app.utils.mongo_client import audit_collection

logger = logging.getLogger("backend_error_logger")


def catat_audit(event, username=None, user_id=None, role=None, success=True, reason=None):
    """Catat peristiwa autentikasi ke koleksi MongoDB auth_audit_logs.

    Password TIDAK PERNAH dicatat. Kegagalan pencatatan tidak boleh menggagalkan login,
    sehingga PyMongoError hanya ditulis sebagai peringatan di log server.
    """
    try:
        audit_collection.insert_one({
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "event": event,                      # LOGIN_SUCCESS / LOGIN_FAILED / REGISTER_SUCCESS
            "success": success,
            "username": (username or "")[:50],
            "user_id": user_id,
            "role": role,
            "reason": reason,
            "ip": request.remote_addr,
            "user_agent": (request.headers.get("User-Agent") or "")[:200],
        })
    except PyMongoError:
        logger.warning("Gagal menyimpan audit autentikasi ke MongoDB (MongoDB tidak dapat diakses).")

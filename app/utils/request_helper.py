from flask import request
from werkzeug.exceptions import BadRequest


def get_json_object():
    """Membaca body request sebagai objek JSON secara aman.

    Semua pelanggaran sintaksis/protokol dijadikan HTTP 400 (BadRequest) sehingga
    ditangkap oleh Global Error Handler dan dijawab dalam format JSON seragam.
    Validasi ISI data (422) dilakukan terpisah oleh skema Marshmallow.
    """
    if not request.is_json:
        raise BadRequest("Header Content-Type wajib application/json")

    payload = request.get_json(silent=True)
    if payload is None:
        raise BadRequest("Sintaksis JSON pada request body rusak atau kosong")

    if not isinstance(payload, dict):
        raise BadRequest("Body JSON harus berupa objek, contoh: {\"key\": \"value\"}")

    return payload

from marshmallow import (
    Schema, fields, validate, validates, validates_schema, ValidationError, EXCLUDE
)

ACTION_REGEX = r"^[A-Z][A-Z0-9_]*$"
ACTION_ERROR = "Action harus huruf besar, angka, atau underscore (contoh: CREATE_PRODUCT)."


# =====================================================================
# MODUL MongoDB Pertemuan 9 — koleksi activity_logs  (POST & PUT /api/v1/logs)
# =====================================================================
class LogCreateSchema(Schema):
    class Meta:
        unknown = EXCLUDE  # field asing (mis. "_id", "timestamp") dari klien dibuang

    user_id = fields.Str(
        required=True,
        validate=validate.Length(min=1, max=50, error="user_id maksimal 50 karakter."),
        error_messages={"required": "Field user_id wajib diisi.", "invalid": "Field user_id harus berupa teks."}
    )
    action = fields.Str(
        required=True,
        validate=[
            validate.Length(min=3, max=50, error="Action harus 3 hingga 50 karakter."),
            validate.Regexp(ACTION_REGEX, error=ACTION_ERROR),
        ],
        error_messages={"required": "Field action wajib diisi.", "invalid": "Field action harus berupa teks."}
    )
    metadata = fields.Dict(
        load_default=dict,
        error_messages={"invalid": "Field metadata harus berupa objek JSON."}
    )

    # Custom validator #1
    @validates("user_id")
    def validate_user_id(self, value, **kwargs):
        if not value.strip():
            raise ValidationError("user_id tidak boleh hanya berisi spasi.")


class LogUpdateSchema(Schema):
    """PUT parsial ($set): hanya action dan metadata yang boleh diubah."""

    class Meta:
        unknown = EXCLUDE

    action = fields.Str(
        validate=[
            validate.Length(min=3, max=50, error="Action harus 3 hingga 50 karakter."),
            validate.Regexp(ACTION_REGEX, error=ACTION_ERROR),
        ],
        error_messages={"invalid": "Field action harus berupa teks."}
    )
    metadata = fields.Dict(
        error_messages={"invalid": "Field metadata harus berupa objek JSON."}
    )

    # Custom validator #2 (level skema)
    @validates_schema
    def minimal_satu_field(self, data, **kwargs):
        if not data:
            raise ValidationError("Kirim minimal salah satu field: action atau metadata.")

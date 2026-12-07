from marshmallow import (
    Schema, fields, validate, validates, validates_schema, ValidationError, EXCLUDE
)


def _tolak_hanya_angka(value, label):
    """Aturan bisnis bersama: nama tidak boleh kosong/spasi saja atau hanya berisi angka."""
    if not value.strip():
        raise ValidationError(f"{label} tidak boleh hanya berisi spasi.")
    if value.strip().isdigit():
        raise ValidationError(f"{label} tidak boleh hanya berisi angka.")


# =====================================================================
# MODUL MySQL Pertemuan 6/7 — tabel products  (POST & PUT /api/v1/db/products)
# =====================================================================
class ProductCreateSchema(Schema):
    class Meta:
        unknown = EXCLUDE  # field asing dibuang (cegah Mass Assignment, mis. "id")

    name = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="Nama produk harus 3 hingga 100 karakter."),
        error_messages={"required": "Field name wajib diisi.", "invalid": "Field name harus berupa teks."}
    )
    price = fields.Float(
        required=True,
        validate=validate.Range(min=1, max=1_000_000_000, error="Harga harus antara 1 hingga 1.000.000.000."),
        error_messages={"required": "Field price wajib diisi.", "invalid": "Field price harus berupa angka."}
    )
    stock = fields.Int(
        load_default=0,
        strict=True,  # 3.5 atau "abc" ditolak, hanya bilangan bulat
        validate=validate.Range(min=0, max=1_000_000, error="Stok harus antara 0 hingga 1.000.000."),
        error_messages={"invalid": "Field stock harus berupa bilangan bulat."}
    )

    # Custom validator #1
    @validates("name")
    def validate_name(self, value, **kwargs):
        _tolak_hanya_angka(value, "Nama produk")


class ProductUpdateSchema(Schema):
    """PUT bersifat parsial: semua field opsional, tetapi minimal satu harus dikirim."""

    class Meta:
        unknown = EXCLUDE

    name = fields.Str(
        validate=validate.Length(min=3, max=100, error="Nama produk harus 3 hingga 100 karakter."),
        error_messages={"invalid": "Field name harus berupa teks."}
    )
    price = fields.Float(
        validate=validate.Range(min=1, max=1_000_000_000, error="Harga harus antara 1 hingga 1.000.000.000."),
        error_messages={"invalid": "Field price harus berupa angka."}
    )
    stock = fields.Int(
        strict=True,
        validate=validate.Range(min=0, max=1_000_000, error="Stok harus antara 0 hingga 1.000.000."),
        error_messages={"invalid": "Field stock harus berupa bilangan bulat."}
    )

    @validates("name")
    def validate_name(self, value, **kwargs):
        _tolak_hanya_angka(value, "Nama produk")

    # Custom validator #2 (level skema)
    @validates_schema
    def minimal_satu_field(self, data, **kwargs):
        if not data:
            raise ValidationError("Kirim minimal salah satu field: name, price, atau stock.")


# =====================================================================
# MODUL MySQL Pertemuan 7 — transaksi Kategori + Produk
# (POST /api/v1/advanced/products/transaction-demo)
# =====================================================================
class TransactionProductSchema(Schema):
    class Meta:
        unknown = EXCLUDE

    category_name = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="Nama kategori harus 3 hingga 100 karakter."),
        error_messages={"required": "Field category_name wajib diisi.", "invalid": "Field category_name harus berupa teks."}
    )
    product_name = fields.Str(
        required=True,
        validate=validate.Length(min=3, max=100, error="Nama produk harus 3 hingga 100 karakter."),
        error_messages={"required": "Field product_name wajib diisi.", "invalid": "Field product_name harus berupa teks."}
    )
    price = fields.Float(
        required=True,
        validate=validate.Range(min=1, max=1_000_000_000, error="Harga harus antara 1 hingga 1.000.000.000."),
        error_messages={"required": "Field price wajib diisi.", "invalid": "Field price harus berupa angka."}
    )

    @validates("category_name")
    def validate_category_name(self, value, **kwargs):
        _tolak_hanya_angka(value, "Nama kategori")

    @validates("product_name")
    def validate_product_name(self, value, **kwargs):
        _tolak_hanya_angka(value, "Nama produk")

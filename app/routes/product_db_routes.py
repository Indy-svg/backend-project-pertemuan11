from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.routes.auth_jwt_routes import role_required
from app.models.product_model import Product, db
from app.schemas.product_schema import ProductCreateSchema, ProductUpdateSchema
from app.utils.request_helper import get_json_object

product_db_bp = Blueprint("product_db", __name__, url_prefix="/api/v1/db/products")

create_schema = ProductCreateSchema()
update_schema = ProductUpdateSchema()


# 1. READ: Ambil Semua Produk dari MySQL
@product_db_bp.route("", methods=["GET"])
@jwt_required()
def get_all_products():
    items = Product.query.all()
    return jsonify(
        {"status": "success", "data": [item.to_dict() for item in items]}
    ), 200


# 2. READ BY ID: Ambil Detail Satu Produk Berdasarkan Primary Key
@product_db_bp.route("/<int:product_id>", methods=["GET"])
@jwt_required()
def get_product_by_id(product_id):
    item = db.session.get(Product, product_id)
    if not item:
        return jsonify({"status": "fail", "message": "Produk tidak ditemukan"}), 404
    return jsonify({"status": "success", "data": item.to_dict()}), 200


# 3. CREATE: Simpan Produk Baru ke MySQL (divalidasi Marshmallow)
@product_db_bp.route("", methods=["POST"])
@jwt_required()
@role_required('admin')
def create_product():
    # 400 jika sintaksis rusak, 422 jika isi tidak lolos skema (ditangani Global Error Handler)
    data = create_schema.load(get_json_object())

    try:
        new_item = Product(name=data["name"], price=data["price"], stock=data["stock"])
        db.session.add(new_item)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise  # diteruskan ke Global Error Handler -> 500 aman + tercatat di log

    return jsonify(
        {
            "status": "success",
            "message": "Produk tersimpan di DB",
            "data": new_item.to_dict(),
        }
    ), 201


# 4. UPDATE: Perbarui Produk Berdasarkan ID (parsial, divalidasi Marshmallow)
@product_db_bp.route("/<int:product_id>", methods=["PUT"])
@jwt_required()
@role_required('admin')
def update_product(product_id):
    # Validasi body lebih dulu (400 / 422), baru cek keberadaan produk (404)
    data = update_schema.load(get_json_object())

    item = db.session.get(Product, product_id)
    if not item:
        return jsonify({"status": "fail", "message": "Produk tidak ditemukan"}), 404

    try:
        item.name = data.get("name", item.name)
        item.price = data.get("price", item.price)
        item.stock = data.get("stock", item.stock)
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise

    return jsonify(
        {
            "status": "success",
            "message": "Produk berhasil diperbarui",
            "data": item.to_dict(),
        }
    ), 200


# 5. DELETE: Hapus Produk dari MySQL
@product_db_bp.route("/<int:product_id>", methods=["DELETE"])
@jwt_required()
@role_required('admin')
def delete_product(product_id):
    item = db.session.get(Product, product_id)
    if not item:
        return jsonify({"status": "fail", "message": "Produk tidak ditemukan"}), 404

    db.session.delete(item)
    db.session.commit()
    return jsonify(
        {"status": "success", "message": "Produk berhasil dihapus dari DB"}
    ), 200

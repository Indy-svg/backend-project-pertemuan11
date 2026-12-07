from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.routes.auth_jwt_routes import role_required
from sqlalchemy.exc import SQLAlchemyError
from app.models.category_product_models import db, Category, ProductItem
from app.schemas.product_schema import TransactionProductSchema
from app.utils.request_helper import get_json_object

advanced_bp = Blueprint('advanced_api', __name__, url_prefix='/api/v1/advanced/products')

transaction_schema = TransactionProductSchema()


# 1. READ: Paginasi dan Pencarian Dinamis (Filtering)
@advanced_bp.route('', methods=['GET'])
@jwt_required()
def get_paginated_products():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 5, type=int)
    search = request.args.get('search', '', type=str)

    query = ProductItem.query
    if search:
        query = query.filter(ProductItem.name.ilike(f"%{search}%"))

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        "status": "success",
        "data": [item.to_dict() for item in pagination.items],
        "pagination": {
            "current_page": pagination.page,
            "per_page": pagination.per_page,
            "total_pages": pagination.pages,
            "total_items": pagination.total
        }
    }), 200


# 2. CREATE: Transaksi Atomik Multi-Tabel (Kategori + Produk) — divalidasi Marshmallow
@advanced_bp.route('/transaction-demo', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_product_with_category_transaction():
    data = transaction_schema.load(get_json_object())

    try:
        cat = Category.query.filter_by(name=data["category_name"]).first()
        if not cat:
            cat = Category(name=data["category_name"])
            db.session.add(cat)
            db.session.flush()  # Memperoleh cat.id sebelum commit akhir

        prod = ProductItem(
            name=data["product_name"],
            price=data["price"],
            category_id=cat.id
        )
        db.session.add(prod)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()  # Transaksi dibatalkan seluruhnya
        raise  # -> Global Error Handler: 500 aman + tercatat di log

    return jsonify({
        "status": "success",
        "message": "Transaksi berhasil disimpan",
        "data": prod.to_dict()
    }), 201

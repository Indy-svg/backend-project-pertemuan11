from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required
from app.routes.auth_jwt_routes import role_required
from app.repositories.product_repo import ProductRepository
from app.services.product_services import ProductService
product_bp = Blueprint('products', __name__, url_prefix='/api/v1/products')
repo = ProductRepository()
service = ProductService(repo)

@product_bp.route('', methods=['GET'])
@jwt_required()
def list_products():
    return jsonify({"status": "success", "data": service.fetch_products()}), 200

@product_bp.route('/<int:product_id>', methods=['GET'])
@jwt_required()
def find_product(product_id):
    resp, code = service.get_product_details(product_id)
    return jsonify(resp), code

@product_bp.route('', methods=['POST'])
@jwt_required()
@role_required('admin')
def create_product():
    data = request.get_json() if request.is_json else None
    resp, code = service.add_new_product(data)
    return jsonify(resp), code
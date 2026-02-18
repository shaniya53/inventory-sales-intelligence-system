from flask import Blueprint, request, jsonify
from extensions import db
from models import Product, Inventory

product_bp = Blueprint('product_bp', __name__)

from flask import Blueprint, request, jsonify
from extensions import db
from models import Product, Inventory

product_bp = Blueprint('product_bp', __name__)


@product_bp.route('/products', methods=['POST'])
def add_product():
    data = request.get_json()

    name = data.get('name')
    category = data.get('category')
    price = data.get('price')

    if not name or not category or not price:
        return jsonify({"error": "All fields are required"}), 400

    if price <= 0:
        return jsonify({"error": "Price must be positive"}), 400

    product = Product(name=name, category=category, price=price)
    db.session.add(product)
    db.session.commit()

    inventory = Inventory(product_id=product.product_id, quantity=0)
    db.session.add(inventory)
    db.session.commit()

    return jsonify({"message": "Product added successfully"}), 201

@product_bp.route('/products', methods=['GET'])
def get_products():
    products = Product.query.all()

    output = []
    for p in products:
        output.append({
            "id": p.product_id,
            "name": p.name,
            "category": p.category,
            "price": p.price,
            "is_active": p.is_active
        })

    return jsonify(output)

@product_bp.route('/products/<int:id>', methods=['PUT'])
def update_product(id):
    product = Product.query.get(id)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    data = request.get_json()

    product.name = data.get('name', product.name)
    product.category = data.get('category', product.category)
    product.price = data.get('price', product.price)

    db.session.commit()

    return jsonify({"message": "Product updated successfully"})

@product_bp.route('/products/<int:id>', methods=['DELETE'])
def delete_product(id):
    product = Product.query.get(id)

    if not product:
        return jsonify({"error": "Product not found"}), 404

    inventory = Inventory.query.filter_by(product_id=id).first()

    if inventory and inventory.quantity > 0:
        return jsonify({"error": "Cannot delete product with stock available"}), 400

    db.session.delete(product)
    db.session.commit()

    return jsonify({"message": "Product deleted successfully"})

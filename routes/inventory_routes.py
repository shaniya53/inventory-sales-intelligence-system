from flask import Blueprint, request, jsonify
from extensions import db
from models import Inventory, Product

inventory_bp = Blueprint('inventory_bp', __name__)

@inventory_bp.route('/inventory/stock-in/<int:product_id>', methods=['POST'])
def stock_in(product_id):
    data = request.get_json()
    quantity = data.get('quantity')

    if not quantity or quantity <= 0:
        return jsonify({"error": "Quantity must be positive"}), 400

    inventory = Inventory.query.filter_by(product_id=product_id).first()

    if not inventory:
        return jsonify({"error": "Product inventory not found"}), 404

    inventory.quantity += quantity
    db.session.commit()

    return jsonify({"message": "Stock updated successfully"})

@inventory_bp.route('/inventory/stock-out/<int:product_id>', methods=['POST'])
def stock_out(product_id):
    data = request.get_json()
    quantity = data.get('quantity')

    if not quantity or quantity <= 0:
        return jsonify({"error": "Quantity must be positive"}), 400

    inventory = Inventory.query.filter_by(product_id=product_id).first()

    if not inventory:
        return jsonify({"error": "Product inventory not found"}), 404

    if inventory.quantity < quantity:
        return jsonify({"error": "Insufficient stock"}), 400

    inventory.quantity -= quantity
    db.session.commit()

    return jsonify({"message": "Stock reduced successfully"})

@inventory_bp.route('/inventory', methods=['GET'])
def view_inventory():
    inventory_list = Inventory.query.all()

    output = []
    for item in inventory_list:
        output.append({
            "product_id": item.product_id,
            "product_name": item.product.name,
            "quantity": item.quantity
        })

    return jsonify(output)

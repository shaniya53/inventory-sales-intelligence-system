from flask import Blueprint, request, jsonify
from extensions import db
from models import Sale, Product, Inventory
from datetime import datetime

sales_bp = Blueprint('sales_bp', __name__)

@sales_bp.route('/sales', methods=['POST'])
def create_sale():
    data = request.get_json()

    product_id = data.get('product_id')
    quantity = data.get('quantity')

    if not product_id or not quantity:
        return jsonify({"error": "Product ID and quantity required"}), 400

    if quantity <= 0:
        return jsonify({"error": "Quantity must be positive"}), 400

    product = Product.query.get(product_id)
    if not product or not product.is_active:
        return jsonify({"error": "Invalid or inactive product"}), 404

    inventory = Inventory.query.filter_by(product_id=product_id).first()
    if not inventory:
        return jsonify({"error": "Inventory record not found"}), 404

    if inventory.quantity < quantity:
        return jsonify({"error": "Insufficient stock"}), 400

    total_price = product.price * quantity

    sale = Sale(
        product_id=product_id,
        quantity=quantity,
        total_price=total_price,
        date=datetime.utcnow()
    )

    inventory.quantity -= quantity

    db.session.add(sale)
    db.session.commit()

    return jsonify({
        "message": "Sale successful",
        "total_price": total_price
    }), 201

@sales_bp.route('/sales', methods=['GET'])
def get_sales():
    sales = Sale.query.all()

    output = []
    for s in sales:
        output.append({
            "sale_id": s.sale_id,
            "product_name": s.product.name,
            "quantity": s.quantity,
            "total_price": s.total_price,
            "date": s.date
        })

    return jsonify(output)

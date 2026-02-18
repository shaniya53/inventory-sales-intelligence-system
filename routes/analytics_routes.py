from flask import Blueprint, jsonify
from services.analytics_service import get_sales_dataframe
from models import Inventory
import pandas as pd

analytics_bp = Blueprint('analytics_bp', __name__)

@analytics_bp.route('/analytics/monthly-revenue', methods=['GET'])
def monthly_revenue():
    df = get_sales_dataframe()

    if df.empty:
        return jsonify({"message": "No sales data available"})

    df['month'] = df['date'].dt.to_period('M').astype(str)

    result = df.groupby('month')['total_price'].sum()

    return jsonify(result.astype(float).to_dict())

@analytics_bp.route('/analytics/fast-moving', methods=['GET'])
def fast_moving():
    df = get_sales_dataframe()

    if df.empty:
        return jsonify({"message": "No sales data available"})

    result = df.groupby('product_name')['quantity'].sum().sort_values(ascending=False)

    return jsonify(result.to_dict())

@analytics_bp.route('/analytics/low-stock', methods=['GET'])
def low_stock():
    inventory = Inventory.query.all()

    alert_list = []

    for item in inventory:
        if item.quantity < 5:
            alert_list.append({
                "product_name": item.product.name,
                "quantity": item.quantity
            })

    return jsonify(alert_list)

import pandas as pd
from models import Sale, Product, Inventory
from extensions import db


def get_sales_dataframe():
    sales = Sale.query.all()

    data = []
    for s in sales:
        data.append({
            "product_id": s.product_id,
            "product_name": s.product.name,
            "category": s.product.category,
            "quantity": s.quantity,
            "total_price": s.total_price,
            "date": s.date
        })

    df = pd.DataFrame(data)
    return df

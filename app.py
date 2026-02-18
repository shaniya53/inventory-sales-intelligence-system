from flask import Flask, render_template, request, redirect
from config import Config
from extensions import db
from models import Product, Sale, Inventory


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    from routes.product_routes import product_bp
    from routes.inventory_routes import inventory_bp
    from routes.sales_routes import sales_bp
    from routes.analytics_routes import analytics_bp

    app.register_blueprint(product_bp)
    app.register_blueprint(inventory_bp)
    app.register_blueprint(sales_bp)
    app.register_blueprint(analytics_bp)

    # ---------------- DASHBOARD ----------------
    @app.route("/")
    def dashboard():
        total_products = Product.query.count()
        total_sales = Sale.query.count()
        sales = Sale.query.all()
        total_revenue = sum(s.total_price for s in sales)

        return render_template(
            "index.html",
            total_products=total_products,
            total_sales=total_sales,
            total_revenue=total_revenue,
        )

    # ---------------- PRODUCTS UI ----------------
    @app.route("/products-ui")
    def products_ui():
        products = Product.query.all()
        return render_template("products.html", products=products)

    @app.route("/add-product-ui", methods=["POST"])
    def add_product_ui():
        name = request.form.get("name")
        category = request.form.get("category")
        price = request.form.get("price")

        if name and category and price:
            product = Product(name=name, category=category, price=float(price))
            db.session.add(product)
            db.session.commit()

            inventory = Inventory(product_id=product.product_id, quantity=0)
            db.session.add(inventory)
            db.session.commit()

        return redirect("/products-ui")

    # ---------------- INVENTORY UI ----------------
    @app.route("/inventory-ui")
    def inventory_ui():
        inventory = Inventory.query.all()
        return render_template("inventory.html", inventory=inventory)

    @app.route("/stock-in-ui/<int:product_id>", methods=["POST"])
    def stock_in_ui(product_id):
        quantity = int(request.form.get("quantity"))

        inventory = Inventory.query.filter_by(product_id=product_id).first()
        if inventory and quantity > 0:
            inventory.quantity += quantity
            db.session.commit()

        return redirect("/inventory-ui")

    @app.route("/stock-out-ui/<int:product_id>", methods=["POST"])
    def stock_out_ui(product_id):
        quantity = int(request.form.get("quantity"))

        inventory = Inventory.query.filter_by(product_id=product_id).first()
        if inventory and quantity > 0 and inventory.quantity >= quantity:
            inventory.quantity -= quantity
            db.session.commit()

        return redirect("/inventory-ui")

    # ---------------- SALES UI ----------------
    @app.route("/sales-ui")
    def sales_ui():
        products = Product.query.all()
        sales = Sale.query.order_by(Sale.date.desc()).all()
        return render_template("sales.html", products=products, sales=sales)

    @app.route("/create-sale-ui", methods=["POST"])
    def create_sale_ui():
        product_id = int(request.form.get("product_id"))
        quantity = int(request.form.get("quantity"))

        product = Product.query.get(product_id)
        inventory = Inventory.query.filter_by(product_id=product_id).first()

        if product and inventory and quantity > 0 and inventory.quantity >= quantity:
            total_price = product.price * quantity

            sale = Sale(
                product_id=product_id, quantity=quantity, total_price=total_price
            )

            inventory.quantity -= quantity

            db.session.add(sale)
            db.session.commit()

        return redirect("/sales-ui")

    # ---------------- ANALYTICS UI ----------------
    @app.route("/analytics-ui")
    def analytics_ui():
        from sqlalchemy import func

        # Monthly revenue
        monthly_data = (
            db.session.query(
                func.strftime("%Y-%m", Sale.date), func.sum(Sale.total_price)
            )
            .group_by(func.strftime("%Y-%m", Sale.date))
            .all()
        )

        monthly_revenue = {month: float(total) for month, total in monthly_data}

        # Product sales quantity
        product_data = (
            db.session.query(Product.name, func.sum(Sale.quantity))
            .join(Sale, Sale.product_id == Product.product_id)
            .group_by(Product.name)
            .all()
        )

        product_sales = {name: qty for name, qty in product_data}

        return render_template(
            "analytics.html",
            monthly_revenue=monthly_revenue,
            product_sales=product_sales,
        )

    return app


app = create_app()

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)

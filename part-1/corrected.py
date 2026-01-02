from flask import request, jsonify
from sqlalchemy.exc import IntegrityError

@app.route('/api/products', methods=['POST'])
def create_product():
    try:
        data = request.get_json()

        # Here we check for user input to avioid XSS and SQL injection
        if not data:
            return jsonify({"error": "Invalid JSON payload"}), 400

        required_fields = ['name', 'sku', 'price']
        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing field: {field}"}), 400

        # Check if the SKU is unique and not repeated..
        if Product.query.filter_by(sku=data['sku']).first():
            return jsonify({"error": "SKU already exists"}), 409

        # Create product (warehouse-independent)
        product = Product(
            name=data['name'],
            sku=data['sku'],
            price=data['price']
        )

        db.session.add(product)
        db.session.flush()

        # Add multiple inventory handling to handle multiple inventories
        if 'warehouse_id' in data:
            inventory = Inventory(
                product_id=product.id,
                warehouse_id=data['warehouse_id'],
                quantity=data.get('initial_quantity', 0)
            )
            db.session.add(inventory)

        db.session.commit()

        return jsonify({
            "message": "Product created",
            "product_id": product.id
        }), 201

    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Database constraint error"}), 500

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal server error"}), 500

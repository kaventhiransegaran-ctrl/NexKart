
from flask import Blueprint, request, jsonify, render_template
from models import db, Product

main = Blueprint('main', __name__)

@main.route('/admin')
def admin():
    return render_template('admin_products.html')

@main.route('/add_product', methods=['POST'])
def add_product():
    data = request.get_json()

    if not data:
        return jsonify({
            "message": "No product information provided"
        }), 400

    name = data.get('name', '').strip()
    price = data.get('price')
    description = data.get('description', '')
    stock = data.get('stock')

    if not name:
        return jsonify({
            "message": "Product name is required"
        }), 400

    try:
        price = float(price)
        stock = int(stock)
    except (ValueError, TypeError):
        return jsonify({
            "message": "Invalid price or stock quantity"
        }), 400

    if price < 0 or stock < 0:
        return jsonify({
            "message": "Price and stock cannot be negative"
        }), 400

    new_product = Product(
        name=name,
        price=price,
        description=description,
        stock=stock
    )

    db.session.add(new_product)
    db.session.commit()

    return jsonify({
        "message": "Product added successfully",
        "product_id": new_product.id
    }), 201

@main.route('/products', methods=['GET'])
def get_products():
    products = Product.query.all()

    result = []

    for p in products:
        result.append({
            "id": p.id,
            "name": p.name,
            "price": p.price,
            "description": p.description,
            "stock": p.stock
        })

    return jsonify(result)

@main.route('/update_product/<int:product_id>', methods=['PUT'])
def update_product(product_id):

    product = db.session.get(Product, product_id)

    if product is None:
        return jsonify({
            "message": "Product not found"
        }), 404

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "No product information provided"
        }), 400

    name = data.get('name', '').strip()
    price = data.get('price')
    description = data.get('description', '')

    if not name:
        return jsonify({
            "message": "Product name is required"
        }), 400

    try:
        price = float(price)
    except (ValueError, TypeError):
        return jsonify({
            "message": "Invalid product price"
        }), 400

    if price < 0:
        return jsonify({
            "message": "Price cannot be negative"
        }), 400

    product.name = name
    product.price = price
    product.description = description

    db.session.commit()

    return jsonify({
        "message": "Product updated successfully"
    })

@main.route('/delete_product/<int:product_id>', methods=['DELETE'])
def delete_product(product_id):

    product = db.session.get(Product, product_id)

    if product is None:
        return jsonify({
            "message": "Product not found"
        }), 404

    db.session.delete(product)
    db.session.commit()

    return jsonify({
        "message": "Product deleted successfully"
    })
@main.route('/update_stock/<int:product_id>', methods=['PUT'])
def update_stock(product_id):

    product = db.session.get(Product, product_id)

    if product is None:
        return jsonify({
            "message": "Product not found"
        }), 404

    data = request.get_json()

    if not data or 'stock' not in data:
        return jsonify({
            "message": "Stock quantity is required"
        }), 400

    try:
        stock = int(data['stock'])
    except (ValueError, TypeError):
        return jsonify({
            "message": "Stock must be a whole number"
        }), 400

    if stock < 0:
        return jsonify({
            "message": "Stock cannot be negative"
        }), 400

    product.stock = stock
    db.session.commit()

    return jsonify({
        "message": "Stock updated successfully"
    })
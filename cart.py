from flask import Blueprint, request, redirect, url_for, render_template, flash
from models import db, Product, CartItem

cart = Blueprint('cart', __name__)


def current_user_id():
    return 1  # temporary: replace when login is ready


@cart.route('/cart')
def view_cart():
    items = CartItem.query.filter_by(user_id=current_user_id()).all()
    total = round(sum(item.product.price * item.quantity for item in items), 2)
    return render_template('cart.html', items=items, total=total)


@cart.route('/cart/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    product = db.get_or_404(Product, product_id)
    quantity = request.form.get('quantity', 0, type=int)

    item = CartItem.query.filter_by(
        user_id=current_user_id(), product_id=product_id
    ).first()
    already_in_cart = item.quantity if item else 0

    if quantity < 1:
        flash('Enter a quantity of at least 1.')
    elif already_in_cart + quantity > product.stock:
        flash(f'Only {product.stock} in stock.')
    else:
        if item:
            item.quantity += quantity
        else:
            db.session.add(CartItem(
                user_id=current_user_id(), product_id=product_id, quantity=quantity
            ))
        db.session.commit()
        flash(f'{product.name} added to cart.')

    return redirect(url_for('cart.view_cart'))


@cart.route('/cart/remove/<int:item_id>', methods=['POST'])
def remove_from_cart(item_id):
    item = CartItem.query.filter_by(
        id=item_id, user_id=current_user_id()
    ).first_or_404()

    db.session.delete(item)
    db.session.commit()

    return redirect(url_for('cart.view_cart'))


@cart.route('/cart/update/<int:item_id>', methods=['POST'])
def update_cart(item_id):
    item = CartItem.query.filter_by(
        id=item_id, user_id=current_user_id()
    ).first_or_404()
    quantity = request.form.get('quantity', 0, type=int)

    if quantity < 1:
        flash('Enter a quantity of at least 1.')
    elif quantity > item.product.stock:
        flash(f'Only {item.product.stock} in stock.')
    else:
        item.quantity = quantity
        db.session.commit()
        flash('Quantity updated.')

    return redirect(url_for('cart.view_cart'))
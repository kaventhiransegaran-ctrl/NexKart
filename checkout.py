from flask import Blueprint, redirect, url_for, render_template, flash
from models import db, CartItem, Order, OrderItem
from cart import current_user_id

checkout = Blueprint('checkout', __name__)


@checkout.route('/checkout')
def summary():
    items = CartItem.query.filter_by(user_id=current_user_id()).all()

    if not items:
        flash('Your cart is empty.')
        return redirect(url_for('cart.view_cart'))

    total = round(sum(item.product.price * item.quantity for item in items), 2)
    return render_template('checkout.html', items=items, total=total)


@checkout.route('/checkout/confirm', methods=['POST'])
def confirm():
    items = CartItem.query.filter_by(user_id=current_user_id()).all()

    if not items:
        flash('Your cart is empty.')
        return redirect(url_for('cart.view_cart'))

    # check the stock again, because it may have changed
    for item in items:
        if item.quantity > item.product.stock:
            flash(f'Only {item.product.stock} of {item.product.name} left.')
            return redirect(url_for('cart.view_cart'))

    total = round(sum(item.product.price * item.quantity for item in items), 2)
    order = Order(user_id=current_user_id(), total=total)
    db.session.add(order)

    for item in items:
        order.items.append(OrderItem(
            product_id=item.product.id,
            product_name=item.product.name,
            unit_price=item.product.price,
            quantity=item.quantity
        ))
        item.product.stock -= item.quantity
        db.session.delete(item)

    db.session.commit()
    return redirect(url_for('checkout.order_placed', order_id=order.id))


@checkout.route('/order/<int:order_id>')
def order_placed(order_id):
    order = Order.query.filter_by(
        id=order_id, user_id=current_user_id()
    ).first_or_404()
    return render_template('order_placed.html', order=order)
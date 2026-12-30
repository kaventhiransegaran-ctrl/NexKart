from flask import Blueprint, redirect, url_for, render_template, flash
from models import CartItem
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
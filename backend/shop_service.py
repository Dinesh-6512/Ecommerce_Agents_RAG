from decimal import Decimal
from typing import Dict, List

from sqlalchemy.orm import Session, joinedload

from models import Cart, CartItem, Order, Product


def get_all_products(db: Session) -> List[Product]:
    """Return all products ordered by id."""
    return db.query(Product).order_by(Product.id.asc()).all()


def get_user_cart_data(db: Session, user_id: int) -> Dict:
    """Return the user's cart items and total."""
    cart = (
        db.query(Cart)
        .options(joinedload(Cart.items).joinedload(CartItem.product))
        .filter(Cart.user_id == user_id)
        .first()
    )
    if not cart or not cart.items:
        return {"items": [], "total": 0.0}

    items = []
    total = Decimal("0.00")
    for item in cart.items:
        price = Decimal(str(item.product.price))
        subtotal = price * item.quantity
        total += subtotal
        items.append(
            {
                "id": item.id,
                "product_id": item.product_id,
                "product_name": item.product.name,
                "price": float(price),
                "quantity": item.quantity,
                "subtotal": float(subtotal),
            }
        )
    return {"items": items, "total": float(total)}


def add_item_to_user_cart(db: Session, user_id: int, product_id: int, quantity: int) -> Dict:
    """Add a product to the user's cart, enforcing stock limits."""
    if quantity <= 0:
        raise ValueError("Quantity must be at least 1")

    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise LookupError("Product not found")

    cart = db.query(Cart).filter(Cart.user_id == user_id).first()
    if not cart:
        cart = Cart(user_id=user_id)
        db.add(cart)
        db.flush()

    cart_item = (
        db.query(CartItem)
        .filter(CartItem.cart_id == cart.id, CartItem.product_id == product.id)
        .first()
    )
    new_quantity = quantity + (cart_item.quantity if cart_item else 0)
    if new_quantity > product.stock:
        raise ValueError("Quantity exceeds available stock")

    if cart_item:
        cart_item.quantity = new_quantity
    else:
        db.add(CartItem(cart_id=cart.id, product_id=product.id, quantity=new_quantity))

    db.commit()
    return get_user_cart_data(db, user_id)


def get_user_orders(db: Session, user_id: int) -> List[Order]:
    """Return the user's own orders, newest first."""
    return (
        db.query(Order)
        .options(joinedload(Order.items))
        .filter(Order.user_id == user_id)
        .order_by(Order.created_at.desc(), Order.id.desc())
        .all()
    )

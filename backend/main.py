import os
import uuid
from contextlib import asynccontextmanager
from decimal import Decimal
from typing import List

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.orm import Session, joinedload

from ai_agent.orchestrator import run_assistant
from ai_agent.tracing import check_langfuse_connection
from auth import (
    create_access_token,
    get_admin_user,
    get_current_user,
    hash_password,
    verify_password,
)
from database import Base, SessionLocal, engine, get_db
from models import CartItem, Order, OrderItem, Product, User
from schemas import (
    AdminOrderOut,
    CartAddRequest,
    CartOut,
    ChatRequest,
    ChatResponse,
    LoginRequest,
    OrderCreateRequest,
    OrderItemOut,
    OrderOut,
    ProductCreate,
    ProductOut,
    RegisterRequest,
    TokenResponse,
)
from shop_service import (
    add_item_to_user_cart,
    get_all_products,
    get_user_cart_data,
    get_user_orders,
)


def seed_sample_products() -> None:
    """Insert sample products only if the products table is empty."""
    db = SessionLocal()
    try:
        if db.query(Product).count() == 0:
            sample_products = [
                Product(
                    name="Wireless Mouse",
                    description="Compact ergonomic wireless mouse with USB receiver.",
                    price=24.99,
                    stock=25,
                ),
                Product(
                    name="Mechanical Keyboard",
                    description="Tactile mechanical keyboard with white backlight.",
                    price=69.99,
                    stock=15,
                ),
                Product(
                    name="USB-C Hub",
                    description="5-in-1 USB-C hub with HDMI and USB 3.0 ports.",
                    price=34.50,
                    stock=20,
                ),
                Product(
                    name="Laptop Stand",
                    description="Adjustable aluminum stand for laptops up to 16 inches.",
                    price=29.00,
                    stock=18,
                ),
            ]
            db.add_all(sample_products)
            db.commit()
    finally:
        db.close()


def seed_demo_users() -> None:
    """Create demo user and admin accounts on startup if they do not exist."""
    db = SessionLocal()
    try:
        demo_accounts = [
            ("Demo User", "user@shop.com", "User@123", False),
            ("Demo Admin", "admin@shop.com", "Admin@123", True),
        ]
        for name, email, password, is_admin in demo_accounts:
            existing = db.query(User).filter(User.email == email).first()
            if not existing:
                db.add(
                    User(
                        name=name,
                        email=email,
                        password_hash=hash_password(password),
                        is_admin=is_admin,
                    )
                )
        db.commit()
    finally:
        db.close()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    seed_sample_products()
    seed_demo_users()
    check_langfuse_connection()
    yield


app = FastAPI(title="Simple E-Commerce API", lifespan=lifespan)

cors_raw = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
cors_origins = [o.strip() for o in cors_raw.split(",") if o.strip() and o.strip() != "*"]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _serialize_order(order: Order) -> OrderOut:
    return OrderOut(
        id=order.id,
        total=float(order.total),
        status=order.status,
        created_at=order.created_at,
        full_name=order.full_name,
        phone=order.phone,
        address=order.address,
        city=order.city,
        postal_code=order.postal_code,
        items=[
            OrderItemOut(
                product_id=item.product_id,
                product_name=item.product_name,
                price=float(item.price),
                quantity=item.quantity,
            )
            for item in order.items
        ],
    )


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    """Verify the backend and Neon PostgreSQL database connection."""
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception:
        raise HTTPException(status_code=500, detail="Database connection failed")


@app.post("/api/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    """Register a new customer account with a hashed password."""
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    user = User(
        name=payload.name.strip(),
        email=payload.email,
        password_hash=hash_password(payload.password),
        is_admin=False,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return {
        "id": user.id,
        "name": user.name,
        "email": user.email,
        "is_admin": user.is_admin,
    }


@app.post("/api/login", response_model=TokenResponse)
def login(payload: LoginRequest, db: Session = Depends(get_db)):
    """Authenticate a user and return a Bearer JWT token and is_admin flag."""
    user = db.query(User).filter(User.email == payload.email).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")

    token = create_access_token(user_id=user.id, is_admin=user.is_admin)
    return TokenResponse(access_token=token, is_admin=user.is_admin)


@app.get("/api/products", response_model=List[ProductOut])
def list_products(db: Session = Depends(get_db)):
    """Return all products."""
    products = get_all_products(db)
    return [
        ProductOut(
            id=p.id,
            name=p.name,
            description=p.description,
            price=float(p.price),
            stock=p.stock,
        )
        for p in products
    ]


@app.post("/api/products", response_model=ProductOut, status_code=201)
def create_product(
    payload: ProductCreate,
    db: Session = Depends(get_db),
    _admin: User = Depends(get_admin_user),
):
    """Create a new product (admin only)."""
    product = Product(
        name=payload.name.strip(),
        description=payload.description.strip(),
        price=payload.price,
        stock=payload.stock,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    return ProductOut(
        id=product.id,
        name=product.name,
        description=product.description,
        price=float(product.price),
        stock=product.stock,
    )


@app.post("/api/cart", response_model=CartOut)
def add_to_cart(
    payload: CartAddRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Add a product to the logged-in user's cart without exceeding stock."""
    try:
        return add_item_to_user_cart(db, current_user.id, payload.product_id, payload.quantity)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/cart", response_model=CartOut)
def get_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return the logged-in user's cart items and total."""
    return get_user_cart_data(db, current_user.id)


@app.post("/api/orders", response_model=OrderOut, status_code=201)
def place_order(
    payload: OrderCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Turn the user's cart into an order, reduce stock, and empty the cart atomically."""
    cart = (
        db.query(Cart)
        .options(joinedload(Cart.items))
        .filter(Cart.user_id == current_user.id)
        .first()
    )
    if not cart or not cart.items:
        raise HTTPException(status_code=400, detail="Cart is empty")

    try:
        total = Decimal("0.00")
        order_items_to_create = []

        for item in cart.items:
            product = (
                db.query(Product)
                .filter(Product.id == item.product_id)
                .with_for_update()
                .first()
            )
            if not product:
                raise HTTPException(status_code=404, detail="Product not found")
            if product.stock < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Not enough stock for {product.name}",
                )

            unit_price = Decimal(str(product.price))
            total += unit_price * item.quantity
            product.stock -= item.quantity
            order_items_to_create.append(
                OrderItem(
                    product_id=product.id,
                    product_name=product.name,
                    price=unit_price,
                    quantity=item.quantity,
                )
            )

        order = Order(
            user_id=current_user.id,
            total=total,
            status="placed",
            full_name=payload.full_name.strip(),
            phone=payload.phone.strip(),
            address=payload.address.strip(),
            city=payload.city.strip(),
            postal_code=payload.postal_code.strip(),
        )
        db.add(order)
        db.flush()

        for order_item in order_items_to_create:
            order_item.order_id = order.id
            db.add(order_item)

        db.query(CartItem).filter(CartItem.cart_id == cart.id).delete()
        db.commit()
        db.refresh(order)
        return _serialize_order(order)
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise HTTPException(status_code=500, detail="Could not place order")


@app.get("/api/orders", response_model=List[OrderOut])
def list_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Return the logged-in user's orders, newest first."""
    orders = get_user_orders(db, current_user.id)
    return [_serialize_order(order) for order in orders]


@app.get("/api/admin/orders", response_model=List[AdminOrderOut])
def list_all_orders(
    db: Session = Depends(get_db),
    _admin: User = Depends(get_admin_user),
):
    """Return all orders with user name and email, newest first (admin read-only)."""
    orders = (
        db.query(Order)
        .options(joinedload(Order.items), joinedload(Order.user))
        .order_by(Order.created_at.desc(), Order.id.desc())
        .all()
    )
    return [
        AdminOrderOut(
            **_serialize_order(order).model_dump(),
            user_name=order.user.name,
            user_email=order.user.email,
        )
        for order in orders
    ]


@app.post("/api/chat", response_model=ChatResponse)
def chat_with_assistant(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
):
    """Route a logged-in user's question through the Shop Assistant orchestrator."""
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Please enter a valid question.")

    role = "admin" if current_user.is_admin else "user"
    request_id = str(uuid.uuid4())
    try:
        result = run_assistant(
            question=question,
            user_id=current_user.id,
            role=role,
            request_id=request_id,
        )
        return ChatResponse(**result)
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Assistant is temporarily unavailable. Please try again.",
        )

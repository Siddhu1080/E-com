from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routes import admin, auth, cart, orders, products
from fastapi import Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session
from .database import get_db
from .models import CartItem, Order, OrderItem, Product

app = FastAPI(title="E-Commerce API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5500",
        "http://127.0.0.1:5500",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
from .database import ensure_sqlite_columns
ensure_sqlite_columns()

app.include_router(admin.router)
app.include_router(auth.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)


@app.get("/")
def root():
    return {"message": "E-Commerce API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/categories")
def categories():
    return [
        {"id": 1, "name": "Furniture"},
        {"id": 2, "name": "Lighting"},
        {"id": 3, "name": "Accessories"},
        {"id": 4, "name": "Tableware"},
    ]


class CheckoutRequest(BaseModel):
    customer_name: str
    customer_email: EmailStr
    phone: str | None = None
    address: str
    session_id: str


@app.post("/checkout")
def checkout(payload: CheckoutRequest, db: Session = Depends(get_db)):
    items = db.query(CartItem).filter(CartItem.session_id == payload.session_id).all()
    if not items:
        raise HTTPException(status_code=400, detail="Your cart is empty")

    total = 0.0
    for item in items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(status_code=404, detail="A cart product no longer exists")
        if product.stock < item.quantity:
            raise HTTPException(status_code=400, detail=f"Not enough stock for {product.name}")
        total += product.price * item.quantity

    order = Order(
        session_id=payload.session_id,
        customer_name=payload.customer_name,
        customer_email=payload.customer_email,
        phone=payload.phone,
        address=payload.address,
        total_amount=total,
        status="confirmed",
    )
    db.add(order)
    db.commit()
    db.refresh(order)

    for item in items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        db.add(OrderItem(
            order_id=order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=product.price,
        ))
        product.stock -= item.quantity
        db.delete(item)
    db.commit()
    return {"id": order.id, "total_amount": total, "status": order.status}

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import CartItem, Product

router = APIRouter(prefix="/cart", tags=["Cart"])


class CartRequest(BaseModel):
    product_id: int
    quantity: int = 1


class QuantityRequest(BaseModel):
    quantity: int


def cart_response(db: Session, session_id: str):
    items = db.query(CartItem).filter(CartItem.session_id == session_id).all()
    result = []
    for item in items:
        product = db.query(Product).filter(Product.id == item.product_id).first()
        if product:
            result.append({
                "id": item.id,
                "product_id": product.id,
                "product_name": product.name,
                "image_url": product.image,
                "unit_price": product.price,
                "quantity": item.quantity,
                "line_total": product.price * item.quantity,
            })
    return result


@router.get("/{session_id}")
def get_cart(session_id: str, db: Session = Depends(get_db)):
    return cart_response(db, session_id)


@router.post("/{session_id}")
def add_to_cart(session_id: str, payload: CartRequest, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == payload.product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    if payload.quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be at least 1")
    if product.stock < payload.quantity:
        raise HTTPException(status_code=400, detail="Not enough stock")

    item = db.query(CartItem).filter(
        CartItem.session_id == session_id,
        CartItem.product_id == payload.product_id,
    ).first()
    if item:
        item.quantity += payload.quantity
    else:
        item = CartItem(session_id=session_id, product_id=payload.product_id, quantity=payload.quantity)
        db.add(item)
    db.commit()
    return cart_response(db, session_id)


@router.put("/{session_id}/{item_id}")
def update_cart_item(
    session_id: str,
    item_id: int,
    payload: QuantityRequest,
    db: Session = Depends(get_db),
):
    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.session_id == session_id,
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    if payload.quantity < 1:
        raise HTTPException(status_code=400, detail="Quantity must be at least 1")
    item.quantity = payload.quantity
    db.commit()
    return cart_response(db, session_id)


@router.delete("/{session_id}/{item_id}")
def remove_from_cart(
    session_id: str,
    item_id: int,
    db: Session = Depends(get_db),
):
    item = db.query(CartItem).filter(
        CartItem.id == item_id,
        CartItem.session_id == session_id,
    ).first()
    if not item:
        raise HTTPException(status_code=404, detail="Cart item not found")
    db.delete(item)
    db.commit()
    return {"message": "Item removed from cart"}

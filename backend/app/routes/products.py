from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..auth import require_admin
from ..database import get_db
from ..models import Product, User

router = APIRouter(prefix="/products", tags=["Products"])

CATEGORIES = [
    {"id": 1, "name": "Furniture"},
    {"id": 2, "name": "Lighting"},
    {"id": 3, "name": "Accessories"},
    {"id": 4, "name": "Tableware"},
]


@router.get("/categories")
def get_categories():
    return CATEGORIES


@router.get("/", include_in_schema=True)
def get_products(
    search: str | None = None,
    category_id: int | None = None,
    db: Session = Depends(get_db),
):
    query = db.query(Product)
    if search:
        term = f"%{search}%"
        query = query.filter(
            Product.name.ilike(term) | Product.description.ilike(term)
        )
    if category_id is not None:
        query = query.filter(Product.category_id == category_id)
    products = query.all()
    return [
        {
            "id": product.id,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "image_url": product.image,
            "stock": product.stock,
            "category_id": product.category_id,
        }
        for product in products
    ]


@router.get("/{product_id}")
def get_product(product_id: int, db: Session = Depends(get_db)):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product


@router.post("/")
def create_product(
    name: str,
    price: float,
    description: str = "",
    image: str = "",
    stock: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    product = Product(name=name, price=price, description=description, image=image, stock=stock)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.put("/{product_id}")
def update_product(
    product_id: int,
    name: str,
    price: float,
    description: str = "",
    image: str = "",
    stock: int = 0,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    product.name = name
    product.price = price
    product.description = description
    product.image = image
    product.stock = stock
    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    db.delete(product)
    db.commit()
    return {"message": "Product deleted successfully"}

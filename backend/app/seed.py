from .database import SessionLocal
from .models import Product


products = [
    {"name": "Wireless Headphones", "description": "Premium wireless headphones with noise cancellation.", "price": 2499, "image": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e", "stock": 25},
    {"name": "Smartphone", "description": "Modern smartphone with a powerful processor and great camera.", "price": 24999, "image": "https://images.unsplash.com/photo-1511707171634-5f897ff02aa9", "stock": 15},
    {"name": "Laptop", "description": "High-performance laptop for work, study and entertainment.", "price": 55999, "image": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853", "stock": 10},
    {"name": "Smart Watch", "description": "Fitness-focused smartwatch with heart-rate and activity tracking.", "price": 3999, "image": "https://images.unsplash.com/photo-1523275335684-37898b6baf30", "stock": 20},
    {"name": "Mechanical Keyboard", "description": "RGB mechanical keyboard with responsive keys.", "price": 2999, "image": "https://images.unsplash.com/photo-1587829741301-dc798b83add3", "stock": 18},
    {"name": "Wireless Mouse", "description": "Ergonomic wireless mouse with precise tracking.", "price": 999, "image": "https://images.unsplash.com/photo-1527814050087-3793815479db", "stock": 30},
    {"name": "Bluetooth Speaker", "description": "Portable speaker with powerful sound and deep bass.", "price": 1799, "image": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1", "stock": 22},
    {"name": "Gaming Controller", "description": "Wireless gaming controller with ergonomic design.", "price": 3499, "image": "https://images.unsplash.com/photo-1592840496694-26d035b52bca", "stock": 12},
    {"name": "USB-C Hub", "description": "Multi-port USB-C hub for laptops and tablets.", "price": 1299, "image": "https://images.unsplash.com/photo-1625842268584-8f3296236761", "stock": 25},
    {"name": "Power Bank", "description": "Fast-charging 20000mAh portable power bank.", "price": 1599, "image": "https://images.unsplash.com/photo-1609592424743-1f3e2b9e0b8e", "stock": 35},
    {"name": "Laptop Backpack", "description": "Water-resistant backpack with dedicated laptop compartment.", "price": 1899, "image": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62", "stock": 20},
    {"name": "Wireless Earbuds", "description": "Compact earbuds with clear sound and long battery life.", "price": 1999, "image": "https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1", "stock": 28},
]


def seed_products():
    db = SessionLocal()
    try:
        for product_data in products:
            existing = db.query(Product).filter(Product.name == product_data["name"]).first()
            if existing:
                existing.description = product_data["description"]
                existing.price = product_data["price"]
                existing.image = product_data["image"]
                if existing.stock is None:
                    existing.stock = product_data["stock"]
            else:
                db.add(Product(**product_data))
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_products()

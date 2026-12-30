from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..auth import require_admin
from ..database import get_db
from ..models import Order, Product, User

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard")
def admin_dashboard(db: Session = Depends(get_db), current_user=Depends(require_admin)):
    orders = db.query(Order).all()
    return {
        "message": "Admin dashboard data",
        "admin": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "role": current_user.role,
        },
        "statistics": {
            "total_users": db.query(User).count(),
            "total_products": db.query(Product).count(),
            "total_orders": db.query(Order).count(),
            "total_revenue": sum(order.total_amount for order in orders),
        },
    }


@router.get("/users")
def get_all_users(db: Session = Depends(get_db), current_user=Depends(require_admin)):
    return [
        {"id": user.id, "name": user.name, "email": user.email, "role": user.role}
        for user in db.query(User).all()
    ]


@router.get("/orders")
def get_all_orders(db: Session = Depends(get_db), current_user=Depends(require_admin)):
    return [
        {"id": order.id, "user_id": order.user_id, "total_amount": order.total_amount, "status": order.status}
        for order in db.query(Order).all()
    ]

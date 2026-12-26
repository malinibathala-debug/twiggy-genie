
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import CartItem, Order, OrderItem, User
from backend.dependencies import get_current_user
from backend.routes.dishes import load_dishes


router = APIRouter(
    prefix="/orders",
    tags=["Orders"]
)


ORDER_STATUSES = [
    "PLACED",
    "ACCEPTED",
    "PREPARING",
    "OUT_FOR_DELIVERY",
    "DELIVERED"
]


# Place an order
@router.post("/place")
def place_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    if not cart_items:
        raise HTTPException(
            status_code=400,
            detail="Your cart is empty"
        )

    dishes = load_dishes()
    dish_lookup = {dish["id"]: dish for dish in dishes}

    total_amount = 0
    order_items_data = []

    for item in cart_items:
        dish = dish_lookup.get(item.dish_id)

        if dish is None:
            raise HTTPException(
                status_code=404,
                detail=f"Dish {item.dish_id} not found"
            )

        subtotal = dish["price"] * item.quantity
        total_amount += subtotal

        order_items_data.append({
            "dish_id": item.dish_id,
            "dish_name": dish["name"],
            "price": dish["price"],
            "quantity": item.quantity,
            "subtotal": subtotal
        })

    try:
        new_order = Order(
            user_id=current_user.id,
            total_amount=round(total_amount),
            status="PLACED"
        )

        db.add(new_order)
        db.flush()

        for item in order_items_data:
            order_item = OrderItem(
                order_id=new_order.id,
                dish_id=item["dish_id"],
                dish_name=item["dish_name"],
                price=round(item["price"]),
                quantity=item["quantity"],
                subtotal=round(item["subtotal"])
            )
            db.add(order_item)

        # Clear cart after successful order creation
        for item in cart_items:
            db.delete(item)

        db.commit()
        db.refresh(new_order)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to place order"
        )

    return {
        "message": "Order placed successfully",
        "order_id": new_order.id,
        "status": new_order.status,
        "total_amount": new_order.total_amount,
        "items": order_items_data
    }


# Get order details
@router.get("/{order_id}")
def get_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return {
        "order_id": order.id,
        "status": order.status,
        "total_amount": order.total_amount,
        "created_at": (
            order.created_at.isoformat()
            if order.created_at else None
        )
    }


# Advance order status (Simulator)
@router.post("/{order_id}/advance-status")
def advance_order_status(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status == "CANCELLED":
        raise HTTPException(
            status_code=400,
            detail="Cancelled orders cannot be advanced"
        )

    if order.status == "DELIVERED":
        return {
            "message": "Order is already delivered",
            "order_id": order.id,
            "status": order.status
        }

    if order.status not in ORDER_STATUSES:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown order status: {order.status}"
        )

    current_index = ORDER_STATUSES.index(order.status)
    next_status = ORDER_STATUSES[current_index + 1]

    try:
        order.status = next_status
        db.commit()
        db.refresh(order)

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update order status"
        )

    return {
        "message": "Order status updated successfully",
        "order_id": order.id,
        "previous_status": ORDER_STATUSES[current_index],
        "current_status": order.status
    }


# Cancel an order
@router.post("/{order_id}/cancel")
def cancel_order(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order.status not in ("PLACED", "ACCEPTED"):
        raise HTTPException(
            status_code=400,
            detail="This order can no longer be cancelled"
        )

    order.status = "CANCELLED"
    db.commit()
    db.refresh(order)

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status
    }

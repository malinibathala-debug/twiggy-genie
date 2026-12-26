
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import CartItem, User
from backend.dependencies import get_current_user
from backend.routes.dishes import load_dishes


router = APIRouter(
    prefix="/cart",
    tags=["Cart"]
)


# Add dish to cart
@router.post("/add/{dish_id}")
def add_to_cart(
    dish_id: str,
    quantity: int = 1,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    if quantity < 1:
        raise HTTPException(
            status_code=400,
            detail="Quantity must be at least 1"
        )

    dishes = load_dishes()

    dish = next(
        (d for d in dishes if d["id"] == dish_id.upper()),
        None
    )

    if dish is None:
        raise HTTPException(
            status_code=404,
            detail="Dish not found"
        )

    cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.dish_id == dish_id.upper()
    ).first()

    if cart_item:
        cart_item.quantity += quantity
    else:
        cart_item = CartItem(
            user_id=current_user.id,
            dish_id=dish_id.upper(),
            quantity=quantity
        )
        db.add(cart_item)

    db.commit()
    db.refresh(cart_item)

    return {
        "message": "Dish added to cart",
        "dish_id": cart_item.dish_id,
        "quantity": cart_item.quantity
    }


# View cart
@router.get("/")
def view_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    dishes = load_dishes()
    dish_lookup = {d["id"]: d for d in dishes}

    items = []
    total = 0

    for item in cart_items:
        dish = dish_lookup.get(item.dish_id)

        if dish:
            subtotal = dish["price"] * item.quantity
            total += subtotal

            items.append({
                "dish_id": item.dish_id,
                "name": dish["name"],
                "price": dish["price"],
                "quantity": item.quantity,
                "subtotal": subtotal
            })

    return {
        "items": items,
        "total_items": sum(item.quantity for item in cart_items),
        "total_price": round(total, 2)
    }


# Remove dish from cart
@router.delete("/remove/{dish_id}")
def remove_from_cart(
    dish_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_item = db.query(CartItem).filter(
        CartItem.user_id == current_user.id,
        CartItem.dish_id == dish_id.upper()
    ).first()

    if not cart_item:
        raise HTTPException(
            status_code=404,
            detail="Cart item not found"
        )

    db.delete(cart_item)
    db.commit()

    return {
        "message": "Dish removed from cart",
        "dish_id": dish_id.upper()
    }

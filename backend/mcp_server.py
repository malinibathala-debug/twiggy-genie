
from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe

from mcp.server.fastmcp import FastMCP, Context
from sqlalchemy.orm import Session

from backend.database import SessionLocal
from backend.models import User, CartItem, Order, OrderItem
from backend.auth import decode_access_token
from backend.routes.dishes import load_dishes
from backend.routes.restaurants import load_restaurants


mcp = FastMCP(
    "Twiggy Genie",
    stateless_http=True,
    json_response=True
)

# Temporary confirmation storage (10-minute expiry)
confirmations = {}


def get_authenticated_user(ctx: Context, db: Session):
    """Authenticate the MCP request using its Bearer token."""

    request = ctx.request_context.request

    if request is None or not hasattr(request, "headers"):
        raise ValueError("HTTP request context unavailable")

    authorization = request.headers.get("authorization", "")

    if not authorization.lower().startswith("bearer "):
        raise ValueError("Authentication required")

    token = authorization[7:].strip()
    payload = decode_access_token(token)

    if not payload:
        raise ValueError("Invalid or expired token")

    try:
        user_id = int(payload.get("sub"))
    except (TypeError, ValueError):
        raise ValueError("Invalid token")

    user = db.query(User).filter(
        User.id == user_id,
        User.is_active == True
    ).first()

    if not user:
        raise ValueError("User not found or inactive")

    return user


def check_diet_and_allergens(dish, user):
    """Check whether a dish matches the user's food profile."""

    veg_type = str(dish.get("veg_type", "")).lower()
    diet = str(user.diet or "any").lower()

    if diet in ("veg", "jain") and veg_type != "veg":
        return False, "Dish does not match vegetarian preference"

    if diet == "eggetarian" and veg_type == "nonveg":
        return False, "Non-vegetarian dish is not allowed"

    if diet == "jain" and not dish.get("jain_friendly", False):
        return False, "Dish is not Jain-friendly"

    dish_allergens = {
        str(a).strip().lower()
        for a in dish.get("allergens", [])
    }

    user_allergens = {
        str(a).strip().lower()
        for a in (user.allergens or [])
    }

    matched = dish_allergens.intersection(user_allergens)

    if matched:
        return False, "Allergen warning: " + ", ".join(sorted(matched))

    return True, "OK"


def get_cart_details(db, user):
    """Calculate the authenticated user's cart."""

    cart_items = db.query(CartItem).filter(
        CartItem.user_id == user.id
    ).all()

    dishes = load_dishes()
    dish_lookup = {dish["id"]: dish for dish in dishes}

    restaurants = load_restaurants()
    restaurant_lookup = {
        restaurant["id"]: restaurant
        for restaurant in restaurants
    }

    items = []
    total = 0

    for cart_item in cart_items:
        dish = dish_lookup.get(cart_item.dish_id)

        if not dish:
            raise ValueError(f"Dish {cart_item.dish_id} not found")

        allowed, message = check_diet_and_allergens(dish, user)

        if not allowed:
            raise ValueError(f"{dish['name']}: {message}")

        restaurant = restaurant_lookup.get(dish["restaurant_id"])

        if not restaurant or not restaurant.get("is_open"):
            raise ValueError(
                f"Restaurant for {dish['name']} is closed or unavailable"
            )

        subtotal = dish["price"] * cart_item.quantity
        total += subtotal

        items.append({
            "dish_id": dish["id"],
            "restaurant_id": dish["restaurant_id"],
            "name": dish["name"],
            "price": dish["price"],
            "quantity": cart_item.quantity,
            "subtotal": subtotal
        })

    return items, round(total)


@mcp.tool()
def search_restaurants(
    city: str,
    cuisine: str = "",
    min_rating: float = 0,
    ctx: Context = None
) -> dict:
    """Search open restaurants by city, cuisine and rating."""

    db = SessionLocal()

    try:
        get_authenticated_user(ctx, db)

        restaurants = load_restaurants()
        results = []

        for restaurant in restaurants:
            if restaurant["city"].lower() != city.lower():
                continue

            if cuisine and cuisine.lower() not in restaurant["cuisine"].lower():
                continue

            if restaurant["rating"] < min_rating:
                continue

            if not restaurant["is_open"]:
                continue

            results.append(restaurant)

        return {
            "count": len(results),
            "restaurants": results
        }

    finally:
        db.close()


@mcp.tool()
def get_menu(
    restaurant_id: str,
    ctx: Context = None
) -> dict:
    """Get menu dishes filtered by user preferences."""

    db = SessionLocal()

    try:
        user = get_authenticated_user(ctx, db)

        dishes = load_dishes()
        results = []

        for dish in dishes:
            if dish["restaurant_id"] != restaurant_id.upper():
                continue

            allowed, reason = check_diet_and_allergens(dish, user)

            if allowed:
                results.append(dish)

        return {
            "restaurant_id": restaurant_id.upper(),
            "count": len(results),
            "dishes": results
        }

    finally:
        db.close()


@mcp.tool()
def add_to_cart(
    dish_id: str,
    quantity: int = 1,
    ctx: Context = None
) -> dict:
    """Add a compatible dish to the authenticated user's cart."""

    db = SessionLocal()

    try:
        user = get_authenticated_user(ctx, db)

        if quantity < 1 or quantity > 20:
            return {"error": "Quantity must be between 1 and 20"}

        dishes = load_dishes()
        dish = next(
            (d for d in dishes if d["id"] == dish_id.upper()),
            None
        )

        if not dish:
            return {"error": "Dish not found"}

        allowed, reason = check_diet_and_allergens(dish, user)

        if not allowed:
            return {"error": reason}

        restaurants = load_restaurants()
        restaurant = next(
            (r for r in restaurants if r["id"] == dish["restaurant_id"]),
            None
        )

        if not restaurant or not restaurant.get("is_open"):
            return {"error": "Restaurant is closed or unavailable"}

        cart_item = db.query(CartItem).filter(
            CartItem.user_id == user.id,
            CartItem.dish_id == dish_id.upper()
        ).first()

        if cart_item:
            if cart_item.quantity + quantity > 20:
                return {"error": "Maximum quantity is 20"}

            cart_item.quantity += quantity

        else:
            cart_item = CartItem(
                user_id=user.id,
                dish_id=dish_id.upper(),
                quantity=quantity
            )
            db.add(cart_item)

        db.commit()

        return {
            "message": "Dish added to cart",
            "dish_id": dish_id.upper(),
            "quantity": cart_item.quantity
        }

    except ValueError as error:
        db.rollback()
        return {"error": str(error)}

    finally:
        db.close()


@mcp.tool()
def view_cart(ctx: Context = None) -> dict:
    """View the authenticated user's cart and total."""

    db = SessionLocal()

    try:
        user = get_authenticated_user(ctx, db)
        items, total = get_cart_details(db, user)

        return {
            "items": items,
            "total_items": sum(item["quantity"] for item in items),
            "total_price": total,
            "budget": user.budget,
            "within_budget": total <= user.budget
        }

    except ValueError as error:
        return {"error": str(error)}

    finally:
        db.close()


@mcp.tool()
def preview_order(ctx: Context = None) -> dict:
    """Preview the cart and generate a 10-minute confirmation ID."""

    db = SessionLocal()

    try:
        user = get_authenticated_user(ctx, db)
        items, total = get_cart_details(db, user)

        if not items:
            return {"error": "Your cart is empty"}

        confirmation_id = token_urlsafe(32)

        confirmations[confirmation_id] = {
            "user_id": user.id,
            "items": [
                {
                    "dish_id": item["dish_id"],
                    "quantity": item["quantity"]
                }
                for item in items
            ],
            "total": total,
            "expires_at": datetime.now(timezone.utc)
            + timedelta(minutes=10)
        }

        return {
            "message": "Order preview generated. Ask the user to confirm before placing the order.",
            "confirmation_id": confirmation_id,
            "items": items,
            "total_amount": total,
            "budget": user.budget,
            "within_budget": total <= user.budget,
            "requires_explicit_confirmation": True,
            "extra_confirmation_required": total > 2000,
            "expires_in_minutes": 10
        }

    except ValueError as error:
        return {"error": str(error)}

    finally:
        db.close()


@mcp.tool()
def place_order(
    confirmation_id: str,
    user_approved: bool = False,
    ctx: Context = None
) -> dict:
    """Place an order only with valid confirmation and approval."""

    db = SessionLocal()

    try:
        user = get_authenticated_user(ctx, db)

        confirmation = confirmations.get(confirmation_id)

        if not confirmation:
            return {"error": "Invalid or expired confirmation ID"}

        if confirmation["user_id"] != user.id:
            return {"error": "This confirmation belongs to another user"}

        if datetime.now(timezone.utc) >= confirmation["expires_at"]:
            confirmations.pop(confirmation_id, None)
            return {"error": "Confirmation expired. Preview your order again."}

        items, total = get_cart_details(db, user)

        if not items:
            return {"error": "Your cart is empty"}

        current_snapshot = sorted(
            (item["dish_id"], item["quantity"])
            for item in items
        )

        confirmed_snapshot = sorted(
            (item["dish_id"], item["quantity"])
            for item in confirmation["items"]
        )

        if current_snapshot != confirmed_snapshot or total != confirmation["total"]:
            confirmations.pop(confirmation_id, None)
            return {
                "error": "Cart changed after preview. Please preview the order again."
            }

        # Extra confirmation for orders above Rs. 2,000
        if total > 2000 and user_approved is not True:
            return {
                "error": "Order exceeds Rs. 2,000. Explicit user approval is required.",
                "requires_explicit_approval": True,
                "total_amount": total
            }

        new_order = Order(
            user_id=user.id,
            total_amount=total,
            status="PLACED"
        )

        db.add(new_order)
        db.flush()

        for item in items:
            db.add(OrderItem(
                order_id=new_order.id,
                dish_id=item["dish_id"],
                dish_name=item["name"],
                price=item["price"],
                quantity=item["quantity"],
                subtotal=item["subtotal"]
            ))

        db.query(CartItem).filter(
            CartItem.user_id == user.id
        ).delete(synchronize_session=False)

        db.commit()
        db.refresh(new_order)

        confirmations.pop(confirmation_id, None)

        return {
            "message": "Order placed successfully",
            "order_id": new_order.id,
            "status": new_order.status,
            "total_amount": new_order.total_amount,
            "items": items
        }

    except ValueError as error:
        db.rollback()
        return {"error": str(error)}

    except Exception:
        db.rollback()
        return {"error": "Unable to place order"}

    finally:
        db.close()


@mcp.tool()
def track_order(
    order_id: int,
    ctx: Context = None
) -> dict:
    """Track an order belonging to the authenticated user."""

    db = SessionLocal()

    try:
        user = get_authenticated_user(ctx, db)

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user.id
        ).first()

        if not order:
            return {"error": "Order not found"}

        return {
            "order_id": order.id,
            "status": order.status,
            "total_amount": order.total_amount,
            "created_at": (
                order.created_at.isoformat()
                if order.created_at else None
            )
        }

    finally:
        db.close()


@mcp.tool()
def cancel_order(
    order_id: int,
    ctx: Context = None
) -> dict:
    """Cancel an eligible order belonging to the authenticated user."""

    db = SessionLocal()

    try:
        user = get_authenticated_user(ctx, db)

        order = db.query(Order).filter(
            Order.id == order_id,
            Order.user_id == user.id
        ).first()

        if not order:
            return {"error": "Order not found"}

        if order.status not in ("PLACED", "ACCEPTED"):
            return {
                "error": "This order can no longer be cancelled",
                "status": order.status
            }

        order.status = "CANCELLED"
        db.commit()

        return {
            "message": "Order cancelled successfully",
            "order_id": order.id,
            "status": order.status
        }

    finally:
        db.close()

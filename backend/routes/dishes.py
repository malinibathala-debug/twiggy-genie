import csv
from pathlib import Path

from fastapi import APIRouter, HTTPException


router = APIRouter(
    prefix="/dishes",
    tags=["Dishes"]
)


# Dataset file location
DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "dishes.csv"
)


# Load dish data
def load_dishes():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        dishes = []

        for row in reader:
            row["spice_level"] = int(row["spice_level"])
            row["price"] = float(row["price"])
            row["prep_minutes"] = int(row["prep_minutes"])
            row["rating"] = float(row["rating"])

            row["jain_friendly"] = (
                row["jain_friendly"].lower() == "true"
            )

            row["allergens"] = [
                item.strip()
                for item in row["allergens"].split(";")
                if item.strip()
            ]

            dishes.append(row)

        return dishes


# Get all dishes with optional filters
@router.get("/")
def get_dishes(
    restaurant_id: str | None = None,
    veg_type: str | None = None,
    max_price: float | None = None,
    jain_friendly: bool | None = None
):
    dishes = load_dishes()

    if restaurant_id:
        dishes = [
            d for d in dishes
            if d["restaurant_id"].upper() == restaurant_id.upper()
        ]

    if veg_type:
        dishes = [
            d for d in dishes
            if d["veg_type"].lower() == veg_type.lower()
        ]

    if max_price is not None:
        dishes = [
            d for d in dishes
            if d["price"] <= max_price
        ]

    if jain_friendly is not None:
        dishes = [
            d for d in dishes
            if d["jain_friendly"] == jain_friendly
        ]

    return {
        "total": len(dishes),
        "dishes": dishes
    }


# Get dish by ID
@router.get("/{dish_id}")
def get_dish(dish_id: str):
    dishes = load_dishes()

    for dish in dishes:
        if dish["id"] == dish_id.upper():
            return dish

    raise HTTPException(
        status_code=404,
        detail="Dish not found"
    )
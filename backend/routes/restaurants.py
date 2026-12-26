import csv
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query


router = APIRouter(
    prefix="/restaurants",
    tags=["Restaurants"]
)


# Dataset file location
DATA_FILE = (
    Path(__file__).resolve().parents[2]
    / "data"
    / "restaurants.csv"
)


# Load restaurant data
def load_restaurants():
    with open(DATA_FILE, "r", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        restaurants = []

        for row in reader:
            row["lat"] = float(row["lat"])
            row["lng"] = float(row["lng"])
            row["rating"] = float(row["rating"])
            row["price_band"] = int(row["price_band"])
            row["is_open"] = row["is_open"].lower() == "true"

            restaurants.append(row)

        return restaurants


# Get all restaurants with optional filters
@router.get("/")
def get_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    is_open: bool | None = None
):
    restaurants = load_restaurants()

    if city:
        restaurants = [
            r for r in restaurants
            if r["city"].lower() == city.lower()
        ]

    if cuisine:
        restaurants = [
            r for r in restaurants
            if cuisine.lower() in r["cuisine"].lower()
        ]

    if is_open is not None:
        restaurants = [
            r for r in restaurants
            if r["is_open"] == is_open
        ]

    return {
        "total": len(restaurants),
        "restaurants": restaurants
    }


# Get restaurant by ID
@router.get("/{restaurant_id}")
def get_restaurant(restaurant_id: str):
    restaurants = load_restaurants()

    for restaurant in restaurants:
        if restaurant["id"] == restaurant_id.upper():
            return restaurant

    raise HTTPException(
        status_code=404,
        detail="Restaurant not found"
    )
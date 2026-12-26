
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Literal

from backend.database import get_db
from backend.models import User
from backend.auth import hash_password, create_access_token


router = APIRouter(
    prefix="/api/eval",
    tags=["Evaluation"]
)


class EvalTokenRequest(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: int = Field(default=500, ge=1)


@router.post("/token")
def create_eval_token(
    profile: EvalTokenRequest,
    db: Session = Depends(get_db)
):
    try:
        email = f"eval_{__import__('uuid').uuid4().hex}@twiggy.local"
        password = __import__('secrets').token_urlsafe(24)

        user = User(
            name="Evaluation User",
            email=email,
            password_hash=hash_password(password),
            city=profile.city,
            diet=profile.diet,
            allergens=profile.allergens,
            budget=profile.budget,
            address=None
        )

        db.add(user)
        db.commit()
        db.refresh(user)

        token = create_access_token({"sub": str(user.id)})

        return {"token": token}

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create evaluation token"
        )

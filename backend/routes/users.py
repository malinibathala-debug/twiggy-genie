from fastapi import APIRouter, Depends

from backend.models import User
from backend.schemas import UserResponse
from backend.dependencies import get_current_user


router = APIRouter(prefix="/users", tags=["Users"])


# Get logged-in user details
@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user
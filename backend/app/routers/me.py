from fastapi import APIRouter, Depends
from app.auth.deps import get_current_user_id

router = APIRouter(tags=["me"])

@router.get("/me")
def me(user_id: str = Depends(get_current_user_id)):
    return {"user_id": user_id}

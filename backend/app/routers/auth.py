from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr
from app.services.user_store import create_user, authenticate_user
from app.auth.jwt import create_access_token

router = APIRouter(prefix="/auth", tags=["auth"])

class RegisterBody(BaseModel):
    email: EmailStr
    password: str

class LoginBody(BaseModel):
    email: EmailStr
    password: str

@router.post("/register")
def register(body: RegisterBody):
    try:
        user = create_user(body.email, body.password)
        return {"user": user}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.post("/login")
def login(body: LoginBody):
    user = authenticate_user(body.email, body.password)
    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = create_access_token({"sub": user["id"], "email": user["email"]})
    return {"access_token": token, "token_type": "bearer", "user": user}

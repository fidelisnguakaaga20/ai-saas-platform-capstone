from passlib.context import CryptContext
from uuid import uuid4

# /// Stage 2: use pbkdf2_sha256 to avoid bcrypt issues on Windows
pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

_USERS_BY_EMAIL: dict[str, dict] = {}

def create_user(email: str, password: str) -> dict:
    if email in _USERS_BY_EMAIL:
        raise ValueError("User already exists")

    user = {
        "id": str(uuid4()),
        "email": email,
        "password_hash": pwd_context.hash(password),
    }
    _USERS_BY_EMAIL[email] = user
    return {"id": user["id"], "email": user["email"]}

def authenticate_user(email: str, password: str) -> dict | None:
    user = _USERS_BY_EMAIL.get(email)
    if not user:
        return None
    if not pwd_context.verify(password, user["password_hash"]):
        return None
    return {"id": user["id"], "email": user["email"]}

def get_user_by_email(email: str) -> dict | None:
    user = _USERS_BY_EMAIL.get(email)
    if not user:
        return None
    return {"id": user["id"], "email": user["email"]}

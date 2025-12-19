from fastapi import Header, HTTPException
from jose import JWTError

from app.auth.jwt import decode_token


def get_current_user_id(
    authorization: str | None = Header(default=None, alias="Authorization")
) -> str:
    """
    Extract user_id from Authorization header.

    Expected header:
    Authorization: Bearer <JWT>
    """

    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    if not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid Authorization header")

    token = authorization.split(" ", 1)[1].strip()

    if not token:
        raise HTTPException(status_code=401, detail="Empty Bearer token")

    try:
        payload = decode_token(token)
        user_id = payload.get("sub")

        if not user_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")

        return user_id

    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

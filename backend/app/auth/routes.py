"""Auth dependency — extracts and validates the current user from the JWT."""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from app.auth.utils import decode_access_token

security = HTTPBearer()


def get_current_user_id(creds: HTTPAuthorizationCredentials = Depends(security)) -> str:
    user_id = decode_access_token(creds.credentials)
    if user_id is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token")
    return user_id

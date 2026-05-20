from fastapi.security import HTTPBearer,HTTPAuthorizationCredentials
from fastapi import Depends
from services.auth_services import verify_token

security=HTTPBearer()
def get_current_user(credentials:HTTPAuthorizationCredentials=Depends(security)):
    """
    Purpose: Validates the bearer token and returns the current user.
    Args:
        credentials: The authorization header containing the JWT.
    Returns:
        String: The username extracted from a valid token.
    """
    token=credentials.credentials
    return verify_token(token)
"""Authentication package - JWT, password hashing, and permissions"""

from .jwt_handler import create_access_token, verify_token, get_current_user
from .password import hash_password, verify_password
from .permissions import require_role, is_admin, is_vet

__all__ = [
    "create_access_token",
    "verify_token",
    "get_current_user",
    "hash_password",
    "verify_password",
    "require_role",
    "is_admin",
    "is_vet",
]

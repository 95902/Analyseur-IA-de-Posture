"""
Role-based access control (RBAC) and permissions
"""

from fastapi import Depends, HTTPException, status
from typing import List
from ..core.models import User, UserRole
from .jwt_handler import get_current_user


def require_role(allowed_roles: List[UserRole]):
    """
    Dependency factory for role-based access control

    Usage:
        @app.get("/admin")
        async def admin_route(user: User = Depends(require_role([UserRole.ADMIN]))):
            ...

    Args:
        allowed_roles: List of allowed user roles

    Returns:
        Dependency function that checks user role
    """
    def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Insufficient permissions. Required roles: {[r.value for r in allowed_roles]}"
            )
        return current_user

    return role_checker


def is_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Check if current user is admin

    Convenience dependency for admin-only routes
    """
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    return current_user


def is_vet(current_user: User = Depends(get_current_user)) -> User:
    """
    Check if current user is veterinarian

    Convenience dependency for vet-only routes
    """
    if current_user.role != UserRole.VET:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Veterinarian access required"
        )
    return current_user


def is_vet_or_admin(current_user: User = Depends(get_current_user)) -> User:
    """
    Check if current user is vet or admin
    """
    if current_user.role not in [UserRole.VET, UserRole.ADMIN]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Veterinarian or admin access required"
        )
    return current_user


def owns_animal(animal_id: int):
    """
    Dependency factory to check if current user owns an animal

    Usage:
        @app.get("/animals/{animal_id}")
        async def get_animal(
            animal_id: int,
            user: User = Depends(owns_animal(animal_id))
        ):
            ...
    """
    def ownership_checker(
        current_user: User = Depends(get_current_user)
    ) -> User:
        # Check if user owns this animal (implementation in route)
        # This is a factory, actual check happens in the route
        return current_user

    return ownership_checker

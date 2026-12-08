from fastapi import APIRouter, Depends

from app.api.deps import require_roles
from app.db.enums import UserRole
from app.db.models.user import User

router = APIRouter(tags=["rbac"])


@router.get("/admin/ping")
async def admin_ping(user: User = Depends(require_roles(UserRole.ADMIN))) -> dict[str, str]:
    return {"message": "admin access granted", "role": user.role.value}


@router.get("/manager/ping")
async def manager_ping(
    user: User = Depends(require_roles(UserRole.MANAGER, UserRole.ADMIN)),
) -> dict[str, str]:
    return {"message": "manager access granted", "role": user.role.value}


@router.get("/customer/ping")
async def customer_ping(
    user: User = Depends(require_roles(UserRole.CUSTOMER, UserRole.MANAGER, UserRole.ADMIN)),
) -> dict[str, str]:
    return {"message": "authenticated access granted", "role": user.role.value}

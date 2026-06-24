from urllib.parse import unquote
from dataclasses import dataclass
from fastapi import Header, HTTPException, status


@dataclass
class CurrentUser:
    id: int
    email: str
    role: str
    full_name: str


def get_current_user(
    x_user_id: str | None = Header(default=None),
    x_user_email: str | None = Header(default=None),
    x_user_role: str | None = Header(default=None),
    x_user_full_name: str | None = Header(default=""),
) -> CurrentUser:
    if not x_user_id or not x_user_email or not x_user_role:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing gateway user headers")
    return CurrentUser(id=int(x_user_id), email=x_user_email, role=x_user_role, full_name=unquote(x_user_full_name or ""))


def require_admin(current_user: CurrentUser) -> None:
    if current_user.role != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin role required")

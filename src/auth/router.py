from typing import Any
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import select, func
from src.auth import crud
from src.auth.dependencies import CurrentUser, SessionDep, get_current_active_superuser
from src.auth.schemas import (
    UserCreate,
    UserPublic,
    UsersPublic,
    UserUpdateMe,
    UpdatePassword,
    UserRegister,
)

users_router = APIRouter(prefix="/users", tags=["users"])


@users_router.get(
    "/",
    response_model=UsersPublic,
    dependencies=[Depends(get_current_active_superuser)],
)
def read_users(session: SessionDep, skip: int = 0, limit: int = 100) -> Any:
    count = session.exec(select(func.count()).select_from(crud.User)).one()
    users = session.exec(select(crud.User).offset(skip).limit(limit)).all()
    return UsersPublic(data=users, count=count)


@users_router.post(
    "/", response_model=UserPublic, dependencies=[Depends(get_current_active_superuser)]
)
def create_user(session: SessionDep, user_in: UserCreate) -> Any:
    user = crud.get_user_by_email(session, user_in.email)
    if user:
        raise HTTPException(
            status_code=400, detail="User with this email already exists"
        )
    return crud.create_user(session, user_in)


@users_router.get("/me", response_model=UserPublic)
def read_user_me(current_user: CurrentUser) -> Any:
    return current_user


@users_router.patch("/me", response_model=UserPublic)
def update_user_me(
    session: SessionDep, user_in: UserUpdateMe, current_user: CurrentUser
) -> Any:
    if user_in.email:
        existing_user = crud.get_user_by_email(session, user_in.email)
        if existing_user and existing_user.id != current_user.id:
            raise HTTPException(status_code=409, detail="Email already exists")
    current_user.sqlmodel_update(user_in.model_dump(exclude_unset=True))
    session.add(current_user)
    session.commit()
    session.refresh(current_user)
    return current_user


@users_router.patch("/me/password")
def update_password_me(
    session: SessionDep, body: UpdatePassword, current_user: CurrentUser
) -> Any:
    if not crud.verify_password(body.current_password, current_user.hashed_password):
        raise HTTPException(status_code=400, detail="Incorrect password")
    if body.current_password == body.new_password:
        raise HTTPException(
            status_code=400, detail="New password cannot be same as old"
        )
    current_user.hashed_password = crud.get_password_hash(body.new_password)
    session.add(current_user)
    session.commit()
    return {"message": "Password updated successfully"}


@users_router.delete("/me")
def delete_user_me(session: SessionDep, current_user: CurrentUser) -> Any:
    if current_user.is_superuser:
        raise HTTPException(
            status_code=403, detail="Superusers cannot delete themselves"
        )
    session.delete(current_user)
    session.commit()
    return {"message": "User deleted successfully"}


@users_router.post("/signup", response_model=UserPublic)
def register_user(session: SessionDep, user_in: UserRegister) -> Any:
    if crud.get_user_by_email(session, user_in.email):
        raise HTTPException(status_code=400, detail="Email already exists")
    user_create = UserCreate.model_validate(user_in)
    return crud.create_user(session, user_create)

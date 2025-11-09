from typing import List

from crud import (create_user, delete_user, get_all_users, get_user_by_id,
                  get_user_with_todos, update_user)
from database import get_session
from fastapi import APIRouter, Depends, HTTPException, status
from schemas import UserCreate, UserRead, UserReadWithTodos, UserUpdate
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", response_model=UserRead, status_code=status.HTTP_201_CREATED)
def create_user_endpoint(user: UserCreate, session: Session = Depends(get_session)):
    try:
        return create_user(session, user)

    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        ) from e

    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Database constraint error.",
        ) from e


@router.get("/", response_model=List[UserRead])
def read_users(
    session: Session = Depends(get_session)
):
    users = get_all_users(session)
    return users


@router.get("/{user_id}", response_model=UserRead)
def read_user(
    user_id: int,
    session: Session = Depends(get_session)
):
    user = get_user_by_id(session, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    return user


@router.get("/{user_id}/todos", response_model=UserReadWithTodos)
def read_todos_for_user(user_id: int, session: Session = Depends(get_session)):
    user = get_user_with_todos(session, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )
    return user


@router.patch("/{user_id}", response_model=UserRead)
def update_user_endpoint(
    user_id: int,
    user_data: UserUpdate,
    session: Session = Depends(get_session)
):
    try:
        user = update_user(session, user_id, user_data)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User with ID {user_id} not found"
            )
        return user

    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Database integrity error (email might already exist)."
        ) from e


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user_endpoint(user_id: int, session: Session = Depends(get_session)):
    deleted = delete_user(session, user_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User with ID {user_id} not found"
        )

    return None

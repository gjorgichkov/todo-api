from typing import List

from crud import (create_todo, delete_todo, get_all_todos, get_todo_by_id,
                  get_user_for_todo, update_todo)
from database import get_session
from fastapi import APIRouter, Depends, HTTPException, status
from schemas import TodoCreate, TodoRead, TodoReadWithUser, TodoUpdate
from sqlalchemy.exc import IntegrityError
from sqlmodel import Session

router = APIRouter(prefix="/todos", tags=["todos"])


@router.post("/", response_model=TodoRead, status_code=status.HTTP_201_CREATED)
def create_todo_endpoint(todo_data: TodoCreate, session: Session = Depends(get_session)):
    try:
        return create_todo(session, todo_data)

    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Database constraint error.",
        ) from e


@router.get("/", response_model=List[TodoRead])
def read_all_todos(
    session: Session = Depends(get_session)
):
    todos = get_all_todos(session)
    return todos


@router.get("/{todo_id}", response_model=TodoRead)
def read_todo(
    todo_id: int,
    session: Session = Depends(get_session)
):
    todo = get_todo_by_id(session, todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found"
        )
    return todo


@router.get("/{todo_id}/user", response_model=TodoReadWithUser)
def read_user_for_todo(todo_id: int, session: Session = Depends(get_session)):
    todo = get_todo_by_id(session, todo_id)
    if not todo:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found",
        )

    user = get_user_for_todo(session, todo_id)
    todo.user = user
    return todo


@router.patch("/{todo_id}", response_model=TodoRead)
def update_todo_endpoint(
    todo_id: int,
    todo_data: TodoUpdate,
    session: Session = Depends(get_session),
):
    try:
        todo = update_todo(session, todo_id, todo_data)
        if not todo:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Todo with ID {todo_id} not found",
            )
        return todo

    except IntegrityError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Database integrity error.",
        ) from e


@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_todo_endpoint(todo_id: int, session: Session = Depends(get_session)):
    deleted = delete_todo(session, todo_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Todo with ID {todo_id} not found",
        )

    return None

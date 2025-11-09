from typing import List, Optional

import bcrypt
from models import Todo, User
from schemas import TodoCreate, TodoUpdate, UserCreate, UserUpdate
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlmodel import Session, select


# USERS
def create_user(session: Session, user_data: UserCreate) -> User:
    existing_user = session.exec(
        select(User).where(User.email == user_data.email)
    ).first()

    if existing_user:
        raise ValueError("Email address already registered.")

    salt = bcrypt.gensalt()
    hashed_pw = bcrypt.hashpw(user_data.password.encode("utf-8"), salt)

    user_data.password = hashed_pw.decode("utf-8")

    new_user = User(**user_data.model_dump())
    session.add(new_user)

    try:
        session.commit()
        session.refresh(new_user)
        return new_user

    except IntegrityError:
        session.rollback()
        raise


def get_user_by_id(session: Session, user_id: int) -> Optional[User]:
    statement = select(User).where(User.id == user_id)
    result = session.exec(statement).first()
    return result


def get_all_users(session: Session) -> List[User]:
    statement = select(User)
    results = session.exec(statement).all()
    return results


def get_user_with_todos(session: Session, user_id: int) -> Optional[User]:
    statement = select(User).where(
        User.id == user_id).options(selectinload(User.todos))
    return session.exec(statement).first()


def update_user(session: Session, user_id: int, user_data: UserUpdate) -> Optional[User]:
    user = session.get(User, user_id)
    if not user:
        return None

    update_data = user_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(user, key, value)

    try:
        session.add(user)
        session.commit()
        session.refresh(user)
        return user
    except IntegrityError as e:
        session.rollback()
        raise IntegrityError(
            f"Database integrity error: {e}", params=None, orig=e) from e


def delete_user(session: Session, user_id: int) -> bool:
    user = session.get(User, user_id)
    if not user:
        return False

    session.delete(user)
    session.commit()
    return True


# TODOS
def create_todo(session: Session, todo_data: TodoCreate) -> Todo:
    new_todo = Todo(**todo_data.model_dump())
    session.add(new_todo)

    try:
        session.commit()
        session.refresh(new_todo)
        return new_todo
    except IntegrityError:
        session.rollback()
        raise


def get_todo_by_id(session: Session, todo_id: int) -> Optional[Todo]:
    statement = select(Todo).where(Todo.id == todo_id)
    result = session.exec(statement).first()
    return result


def get_all_todos(session: Session) -> List[Todo]:
    statement = select(Todo)
    results = session.exec(statement).all()
    return results


def get_user_for_todo(session: Session, todo_id: int):
    statement = select(User).join(Todo).where(Todo.id == todo_id)
    result = session.exec(statement).first()
    return result


def update_todo(session: Session, todo_id: int, todo_data: TodoUpdate) -> Optional[Todo]:
    todo = session.get(Todo, todo_id)
    if not todo:
        return None

    update_data = todo_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(todo, key, value)

    try:
        session.add(todo)
        session.commit()
        session.refresh(todo)
        return todo
    except IntegrityError as e:
        session.rollback()
        raise IntegrityError(
            f"Database integrity error: {e}", params=None, orig=e
        ) from e


def delete_todo(session: Session, todo_id: int) -> bool:
    todo = session.get(Todo, todo_id)
    if not todo:
        return False

    session.delete(todo)
    session.commit()
    return True

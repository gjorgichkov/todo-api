from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr


# USERS
class UserCreate(BaseModel):
    first_name: str
    last_name: str
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[EmailStr] = None
    password: Optional[str] = None


class UserRead(BaseModel):
    id: int
    first_name: str
    last_name: str
    email: EmailStr
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# TODOS
class TodoCreate(BaseModel):
    user_id: int
    title: str
    description: str


class TodoUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    finished: Optional[bool] = None


class TodoRead(BaseModel):
    id: int
    user_id: int
    title: str
    description: str
    finished: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# NESTED SCHEMAS
class UserReadWithTodos(UserRead):
    todos: Optional[List[TodoRead]] = None


class TodoReadWithUser(TodoRead):
    user: Optional[UserRead] = None

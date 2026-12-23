"""Pydantic-модели запросов и ответов API (п. 8 методических указаний)."""

from pydantic import BaseModel, ConfigDict


class RoleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class UserResponse(BaseModel):
    """Ответ GET /users/{user_id} и PUT /users/{user_id}."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    role_id: int
    role: RoleResponse


class UserCreate(BaseModel):
    """Ответ POST /users: имя пользователя и название его роли."""

    id: int
    name: str
    role: str

"""FastAPI-приложение: GET, POST, PUT, DELETE для users (п. 8 и 9 задания)."""

import uvicorn
from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from config import get_db
from models import Role, User
from response_models import UserCreate, UserResponse

app = FastAPI(
    title="FastAPI + ORM",
    description="API пользователей и ролей на FastAPI, SQLAlchemy и PostgreSQL",
    docs_url="/docs",
    redoc_url="/redoc",
)

ROLE_NAMES = ("пользователь", "админ", "помощник")


def get_user_or_404(session: Session, user_id: int) -> User:
    user = session.scalar(
        select(User)
        .options(selectinload(User.role))
        .where(User.id == user_id)
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Пользователь с id={user_id} не найден",
        )
    return user


def get_role_or_400(session: Session, role_name: str) -> Role:
    role = session.scalar(select(Role).where(Role.name == role_name))
    if role is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Роли «{role_name}» нет. Доступны: {', '.join(ROLE_NAMES)}",
        )
    return role


# ---------------------------------------------------------------------------
# GET: получить пользователя по id
# ---------------------------------------------------------------------------
@app.get("/users/{user_id}", response_model=UserResponse, tags=["Пользователи"])
async def get_user(user_id: int, db: Session = Depends(get_db)):
    try:
        return get_user_or_404(db, user_id)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Ошибка чтения БД: {exc}") from exc


# ---------------------------------------------------------------------------
# POST: добавить пользователя (роль ищется по названию)
# ---------------------------------------------------------------------------
@app.post(
    "/users",
    response_model=UserCreate,
    status_code=status.HTTP_201_CREATED,
    tags=["Пользователи"],
)
async def create_user(name: str, role: str, db: Session = Depends(get_db)):
    try:
        role_obj = get_role_or_400(db, role)
        user = User(name=name, role_id=role_obj.id)
        db.add(user)
        db.commit()
        db.refresh(user)
        return UserCreate(id=user.id, name=user.name, role=role_obj.name)
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ошибка записи в БД: {exc}") from exc


# ---------------------------------------------------------------------------
# PUT (самостоятельное задание): обновить имя и/или роль пользователя
# ---------------------------------------------------------------------------
@app.put("/users/{user_id}", response_model=UserResponse, tags=["Пользователи"])
async def update_user(
    user_id: int,
    name: str | None = None,
    role: str | None = None,
    db: Session = Depends(get_db),
):
    try:
        user = get_user_or_404(db, user_id)
        if name is not None:
            user.name = name
        if role is not None:
            user.role = get_role_or_400(db, role)
        db.commit()
        db.refresh(user)
        return user
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ошибка обновления БД: {exc}") from exc


# ---------------------------------------------------------------------------
# DELETE (самостоятельное задание): удалить пользователя по id
# ---------------------------------------------------------------------------
@app.delete("/users/{user_id}", tags=["Пользователи"])
async def delete_user(user_id: int, db: Session = Depends(get_db)):
    try:
        user = get_user_or_404(db, user_id)
        db.delete(user)
        db.commit()
        return {"message": f"Пользователь с id={user_id} удалён"}
    except HTTPException:
        raise
    except Exception as exc:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Ошибка удаления из БД: {exc}") from exc


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)

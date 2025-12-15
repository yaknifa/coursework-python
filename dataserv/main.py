from fastapi import FastAPI, Depends, Query, HTTPException
from sqlalchemy.orm import Session
from .database import SessionLocal, engine
from .models import CartoonEntity, GenreEntity, GENRES_DICT, genre_ids_to_names, genre_names_to_ids
from .events import emit_cartoon_event
from pydantic import BaseModel, field_validator
from jose import jwt
import logging

# 🔥 NEW
log = logging.getLogger(__name__)

GenreEntity.metadata.create_all(bind=engine)
CartoonEntity.metadata.create_all(bind=engine)

app = FastAPI(title="API хранения мультфильмов")

SECRET = "ULTRA_SECRET_KEY"
ALGO = "HS256"


# 🔥 NEW — ПРИ СТАРТЕ СЕРВИСА
@app.on_event("startup")
def emit_all_cartoons_on_startup():
    db = SessionLocal()
    try:
        cartoons = db.query(CartoonEntity).all()
        log.warning("DATASERV STARTUP: emitting %s cartoons", len(cartoons))

        for c in cartoons:
            emit_cartoon_event({
                "id": c.id,
                "name": c.name,
                "synopsis": c.synopsis,
                "genre_ids": c.genre_ids or []
            })

    finally:
        db.close()


class CartoonCreate(BaseModel):
    name: str
    synopsis: str
    genre_ids: list[int]

    @field_validator('name')
    @classmethod
    def validate_name(cls, v):
        if not v or not v.strip():
            raise ValueError('Name cannot be empty')
        return v

    @field_validator('synopsis')
    @classmethod
    def validate_synopsis(cls, v):
        if not v or not v.strip():
            raise ValueError('Synopsis cannot be empty')
        return v

    @field_validator('genre_ids')
    @classmethod
    def validate_genre_ids(cls, v):
        if not v or len(v) == 0:
            raise ValueError('At least one genre is required')
        return v


class CartoonUpdate(BaseModel):
    name: str | None = None
    synopsis: str | None = None
    genre_ids: list[int] | None = None


def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_admin_user(token: str = Query(None)) -> int:
    if not token:
        raise HTTPException(403, "Unauthorized: token required")
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        role = payload.get("role", "user")
        if role != "admin":
            raise HTTPException(403, "Forbidden: admin access required")
        return int(payload.get("sub"))
    except HTTPException:
        raise
    except:
        raise HTTPException(403, "Unauthorized: invalid token")


@app.get("/genres")
def genres(db: Session = Depends(db_session)):
    return db.query(GenreEntity).all()


@app.post("/cartoons")
def add_cartoon(
    body: CartoonCreate,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    admin_id = get_admin_user(token)

    cartoon = CartoonEntity(
        name=body.name,
        synopsis=body.synopsis,
        genre_ids=body.genre_ids
    )
    db.add(cartoon)
    db.commit()

    emit_cartoon_event({
        "id": cartoon.id,
        "name": body.name,
        "synopsis": body.synopsis,
        "genre_ids": body.genre_ids
    })

    return {
        "id": cartoon.id,
        "name": body.name,
        "synopsis": body.synopsis,
        "genre_ids": body.genre_ids,
        "message": "Поздравляю, мульт загружен в бд"
    }


@app.get("/cartoons")
def all_cartoons(db: Session = Depends(db_session)):
    cartoons = db.query(CartoonEntity).all()
    result = []
    for cartoon in cartoons:
        genre_ids = cartoon.genre_ids or []
        result.append({
            "id": cartoon.id,
            "name": cartoon.name,
            "synopsis": cartoon.synopsis,
            "genre_ids": genre_ids,
            "genre_names": genre_ids_to_names(genre_ids)
        })
    return result


@app.put("/cartoons/{cartoon_id}/change")
def update_cartoon(
    cartoon_id: int,
    body: CartoonUpdate,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    admin_id = get_admin_user(token)

    cartoon = db.query(CartoonEntity).get(cartoon_id)
    if not cartoon:
        raise HTTPException(404, f"Cartoon {cartoon_id} not found")

    if body.name is not None:
        cartoon.name = body.name
    if body.synopsis is not None:
        cartoon.synopsis = body.synopsis

    db.commit()

    emit_cartoon_event({
        "id": cartoon.id,
        "name": cartoon.name,
        "synopsis": cartoon.synopsis,
        "genre_ids": cartoon.genre_ids or [],
        "updated": True
    })

    return {
        "id": cartoon.id,
        "name": cartoon.name,
        "synopsis": cartoon.synopsis,
        "genre_ids": cartoon.genre_ids or [],
        "genre_names": genre_ids_to_names(cartoon.genre_ids or []),
        "message": "Инфа по мульту обновлена"
    }


@app.delete("/cartoons/{cartoon_id}/delete")
def delete_cartoon(
    cartoon_id: int,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    admin_id = get_admin_user(token)

    cartoon = db.query(CartoonEntity).get(cartoon_id)
    if not cartoon:
        raise HTTPException(404, f"Cartoon {cartoon_id} not found")

    cartoon_name = cartoon.name
    db.delete(cartoon)
    db.commit()

    emit_cartoon_event({
        "id": cartoon_id,
        "name": cartoon_name,
        "deleted": True
    })

    return {
        "id": cartoon_id,
        "name": cartoon_name,
        "message": "Мульт удалён"
    }

from fastapi import FastAPI, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from authserv.database import SessionLocal, engine
from authserv.models import UserEntity, GENRES_DICT, genre_ids_to_names
from authserv.security import crypt_pass, verify_pass, forge_token, SECRET, ALGO
from authserv.events import emit_genre_event
from authserv.schemas import GenreUpdate
from jose import jwt


UserEntity.metadata.create_all(bind=engine)

app = FastAPI(title="API авторизации")

def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Query(None, description="JWT из /auth/login")) -> int:
    if not token:
        raise HTTPException(403)
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        user_id = int(payload.get("sub"))
        return user_id
    except:
        raise HTTPException(403)

def get_admin_user(token: str = Query(None, description="JWT token from /auth/login")) -> int:
    if not token:
        raise HTTPException(403)
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        user_id = int(payload.get("sub"))
        role = payload.get("role", "user")
        if role != "admin":
            raise HTTPException(403)
        return user_id
    except HTTPException:
        raise
    except:
        raise HTTPException(403)

@app.post("/auth/register")
def register(
    login: str = Query(..., description="Имя пользователя"),
    password: str = Query(..., description="Пароль"),
    db: Session = Depends(db_session)
):
    existing = db.query(UserEntity).filter_by(login_name=login).first()
    if existing:
        raise HTTPException(status_code=400, detail="User already exists")

    user = UserEntity(
        login_name=login,
        passhash_blob=crypt_pass(password),
        genre_matrix=[]
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    return {
        "id": user.id,
        "username": user.login_name,
        "status": "Создан, приветствую"
    }

@app.post("/auth/login")
def login(
    login: str = Query(..., description="Имя пользователя"),
    password: str = Query(..., description="Пароль"),
    db: Session = Depends(db_session)
):
    """Получить токен для входа. Возвращает токен и id пользователя."""
    user = db.query(UserEntity).filter_by(login_name=login).first()
    if not user or not verify_pass(password, user.passhash_blob):
        raise HTTPException(401, "invalid credentials")

    return {"token": forge_token(user.id, user.user_role), "uid": user.id}

@app.post("/auth/genres")
def update_genres(
    uid: int,
    body: GenreUpdate,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    """Установить любимые жанры. Требуется авторизация. Жанры: Комедия - 1; Приключения - 2; Семейный - 3; Фэнтези - 4; Мелодрама - 5; Хоррор - 6; Аниме - 7; Фантастика - 8; Драма - 9; История - 10; Сказка - 11; Романтика - 12; Экшен - 13; Музыкальный - 14; Спорт - 15; Детектив - 16; Мистика - 17; Военный - 18; Киберпанк - 19; Постапокалипсис - 20; Биография - 21; Школа - 22; Пародия - 23; Стёб - 24; Артхаус - 25; Триллер - 26."""
    current_user = get_current_user(token)
    
    if current_user != uid:
        raise HTTPException(403)
    
    genres = body.genres
    if not 0 <= len(genres) <= 7:
        raise HTTPException(400)

    user = db.query(UserEntity).get(uid)
    if not user:
        raise HTTPException(404)
    
    user.genre_matrix = genres
    db.commit()

    emit_genre_event(uid, genres)
    return {"ok": True, "genres_set": len(genres)}

@app.get("/auth/genres")
def get_user_genres(
    uid: int,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    """Получить жанры пользователя. Требуется авторизация."""
    current_user = get_current_user(token)
    
    if current_user != uid:
        raise HTTPException(403)
    
    user = db.query(UserEntity).get(uid)
    if not user:
        raise HTTPException(404)
    
    genre_ids = user.genre_matrix or []
    genre_names = genre_ids_to_names(genre_ids)
    
    return {
        "user_id": uid,
        "genre_ids": genre_ids,
        "genres": genre_names
    }

@app.get("/auth/get_genres")
def get_genres():
    """Получить список всех 26 доступных жанров."""
    return {"genres": GENRES_DICT}

@app.delete("/auth/delete")
def delete_account(
    uid: int,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    """Удалить свой аккаунт. Требуется авторизация."""
    current_user = get_current_user(token)
    
    if current_user != uid:
        raise HTTPException(403)
    
    user = db.query(UserEntity).get(uid)
    if not user:
        raise HTTPException(404)
    
    login = user.login_name
    db.delete(user)
    db.commit()
    
    emit_genre_event(uid, [])
    
    return {
        "user_id": uid,
        "login": login,
        "message": "Удалено"
    }

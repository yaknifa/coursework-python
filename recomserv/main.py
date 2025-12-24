from fastapi import FastAPI, Depends, HTTPException, Query
from threading import Thread
from sqlalchemy.orm import Session
from recomserv.events import consume, user_genres, cartoons
from recomserv.logic import build_recommendations
from recomserv.database import SessionLocal
from recomserv.models import ViewHistory
from pydantic import BaseModel
from jose import jwt
from recomserv.database import engine, Base
from recomserv import models

Base.metadata.create_all(bind=engine)

app = FastAPI(title="API рекомендаций")

SECRET = "ULTRA_SECRET_KEY"
ALGO = "HS256"

class MarkWatchedRequest(BaseModel):
    watched: bool = True

def db_session():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def get_current_user(token: str = Query(None)) -> int:
    if not token:
        raise HTTPException(403)
    try:
        payload = jwt.decode(token, SECRET, algorithms=[ALGO])
        user_id = int(payload.get("sub"))
        return user_id
    except:
        raise HTTPException(403)

Thread(target=consume, daemon=True).start()

@app.get("/recommendations")
def recommend(
    uid: int,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    """Получить персональные рекомендации мультфильмов. Требуется авторизация."""
    current_user = get_current_user(token)
    
    if current_user != uid:
        raise HTTPException(403)
    
    return build_recommendations(
    uid=uid,
    user_genres=user_genres,
    cartoons=cartoons,
    token=token,
    db=db
)

@app.post("/watch/{user_id}/{cartoon_id}")
def mark_watched(
    user_id: int,
    cartoon_id: int,
    token: str = Query(None),
    body: MarkWatchedRequest = None,
    db: Session = Depends(db_session)
):
    """Отметить мультфильм как просмотренный. Требуется авторизация."""
    current_user = get_current_user(token)
    
    if current_user != user_id:
        raise HTTPException(403)
    
    watched = body.watched if body else True
    
    record = db.query(ViewHistory).filter(
        ViewHistory.user_id == user_id,
        ViewHistory.cartoon_id == cartoon_id
    ).first()
    
    if not record:
        record = ViewHistory(user_id=user_id, cartoon_id=cartoon_id, watched=watched)
        db.add(record)
    else:
        record.watched = watched
    
    db.commit()
    return {
        "ok": True,
        "user_id": user_id,
        "cartoon_id": cartoon_id,
        "watched": watched
    }

@app.get("/watch-history/{user_id}")
def get_watch_history(
    user_id: int,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    """Получить историю просмотров. Требуется авторизация."""
    current_user = get_current_user(token)
    
    if current_user != user_id:
        raise HTTPException(403)
    
    history = db.query(ViewHistory).filter(
        ViewHistory.user_id == user_id,
        ViewHistory.watched == True
    ).all()
    
    watched_ids = [h.cartoon_id for h in history]
    return {
        "user_id": user_id,
        "watched_count": len(watched_ids),
        "watched_cartoons": watched_ids
    }

@app.delete("/watch/{user_id}/{cartoon_id}/delete")
def delete_watch_mark(
    user_id: int,
    cartoon_id: int,
    token: str = Query(None),
    db: Session = Depends(db_session)
):
    """Удалить пометку о просмотре. Требуется авторизация."""
    current_user = get_current_user(token)
    
    if current_user != user_id:
        raise HTTPException(403)
    
    record = db.query(ViewHistory).filter(
        ViewHistory.user_id == user_id,
        ViewHistory.cartoon_id == cartoon_id
    ).first()
    
    if not record:
        raise HTTPException(404, f"Метки просмотра у {cartoon_id} не существует")
    
    db.delete(record)
    db.commit()
    
    return {
        "ok": True,
        "user_id": user_id,
        "cartoon_id": cartoon_id,
        "message": "Метка просмотра убрана"
    }

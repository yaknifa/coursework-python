from sqlalchemy import Column, Integer, JSON, DateTime, Float, func, Boolean
from .database import Base

GENRES_DICT = {
    1: "Комедия", 2: "Приключения", 3: "Семейный", 4: "Фэнтези",
    5: "Мелодрама", 6: "Хоррор", 7: "Аниме", 8: "Фантастика",
    9: "Драма", 10: "История", 11: "Сказка", 12: "Романтика",
    13: "Экшен", 14: "Музыкальный", 15: "Спорт", 16: "Детектив",
    17: "Мистика", 18: "Военный", 19: "Киберпанк", 20: "Постапокалипсис",
    21: "Биография", 22: "Школа", 23: "Пародия", 24: "Стёб",
    25: "Артхаус", 26: "Триллер"
}

GENRES_REVERSE = {v: k for k, v in GENRES_DICT.items()}

def genre_ids_to_names(genre_ids: list[int]) -> list[str]:
    return [GENRES_DICT.get(id, f"Unknown-{id}") for id in genre_ids]

class ZapProfile(Base):
    __tablename__ = "zap_profiles"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, unique=True)
    meta_json = Column(JSON, default={})
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

class ZapRec(Base):
    __tablename__ = "zap_recs"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer)
    title_id = Column(Integer)
    score = Column(Float)
    computed_at = Column(DateTime(timezone=True), server_default=func.now())

class ViewHistory(Base):
    __tablename__ = "view_history"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    cartoon_id = Column(Integer, nullable=False)
    watched = Column(Boolean, default=False)
    watched_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

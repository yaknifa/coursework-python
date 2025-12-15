from sqlalchemy import Column, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from dataserv.database import Base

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

def genre_names_to_ids(genre_names: list[str]) -> list[int]:
    return [GENRES_REVERSE.get(name, 0) for name in genre_names if name in GENRES_REVERSE]

class GenreEntity(Base):
    __tablename__ = "genres"
    id = Column(Integer, primary_key=True)
    label = Column(String, unique=True)

class CartoonEntity(Base):
    __tablename__ = "cartoons"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    synopsis = Column(Text)
    genre_ids = Column(JSONB, default=[])

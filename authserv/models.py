from sqlalchemy import Column, Integer, String, JSON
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

def genre_names_to_ids(genre_names: list[str]) -> list[int]:
    """Преобразовать названия жанров в их ID.
    
    Пример: ["Комедия", "Аниме"] → [1, 7]
    """
    return [GENRES_REVERSE.get(name, 0) for name in genre_names if name in GENRES_REVERSE]

def genre_ids_to_names(genre_ids: list[int]) -> list[str]:
    """Преобразовать ID жанров в их названия.
    
    Пример: [1, 7] → ["Комедия", "Аниме"]
    """
    return [GENRES_DICT.get(id, f"Unknown-{id}") for id in genre_ids]

class UserEntity(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    login_name = Column(String, unique=True, nullable=False)
    passhash_blob = Column(String, nullable=False)
    user_role = Column(String, default="user")
    genre_matrix = Column(JSON)

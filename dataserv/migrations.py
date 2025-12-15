from dataserv.database import engine, SessionLocal
from dataserv.models import GenreEntity, Base

Base.metadata.create_all(bind=engine)


GENRES = [
    "Комедия", "Приключения", "Семейный", "Фэнтези", "Мелодрама",
    "Хоррор", "Аниме", "Фантастика", "Драма", "История",
    "Сказка", "Романтика", "Экшен", "Музыкальный", "Спорт", 
    "Детектив", "Мистика", "Военный", "Киберпанк", "Постапокалипсис", 
    "Биография", "Школа", "Пародия", "Стёб", "Пародия", "Артхаус"
]


db = SessionLocal()
for g in GENRES:
    if not db.query(GenreEntity).filter_by(label=g).first():
        db.add(GenreEntity(label=g))
db.commit()
db.close()

from recomserv.database import engine, Base

Base.metadata.create_all(bind=engine)

print("булевая таблица просмотров создана:")

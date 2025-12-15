import logging
import requests

log = logging.getLogger(__name__)

AUTH_GENRES_URL = "http://127.0.0.1:8000/auth/genres"


def fetch_user_genres_from_auth(uid: int, token: str) -> list[int]:
    try:
        resp = requests.get(
            AUTH_GENRES_URL,
            params={"uid": uid, "token": token},
            timeout=3
        )
        if resp.status_code != 200:
            return []
        data = resp.json()
        return [int(g) for g in data.get("genre_ids", [])]
    except Exception as e:
        log.warning("Failed to fetch genres from auth: %s", e)
        return []


def build_recommendations(uid, user_genres, cartoons, token=None, db=None):
    log.warning("CARTOONS COUNT = %s", len(cartoons))

    # 1. жанры пользователя
    if uid not in user_genres or not user_genres.get(uid):
        genres = fetch_user_genres_from_auth(uid, token)
        if not genres:
            return {"message": "Пользователь пока не имеет любимых жанров"}
        user_genres[uid] = genres

    user_fav_genres = set(user_genres[uid])

    # 2. просмотренные мультфильмы
    watched_ids = set()
    if db:
        try:
            from .models import ViewHistory
            watched = db.query(ViewHistory.cartoon_id).filter(
                ViewHistory.user_id == uid,
                ViewHistory.watched == True
            ).all()
            watched_ids = {row[0] for row in watched}
        except Exception as e:
            log.warning("Failed to load watch history: %s", e)

    # 3. рекомендации
    recommendations = []

    for cartoon in cartoons:
        cartoon_id = cartoon.get("id")
        if not cartoon_id:
            continue

        if cartoon_id in watched_ids:
            continue

        cartoon_genres = set(cartoon.get("genre_ids") or [])
        if not cartoon_genres:
            continue

        matched = user_fav_genres & cartoon_genres
        matched_count = len(matched)

        # минимум 3 совпадения
        if matched_count < 3:
            continue

        recommendations.append({
            "id": cartoon_id,
            "name": cartoon.get("name"),
            "synopsis": cartoon.get("synopsis"),
            "matched_genres": list(matched),
            "matched_count": matched_count
        })

    return {
        "user_id": uid,
        "count": len(recommendations),
        "recommendations": recommendations
    }

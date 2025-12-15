import asyncio, json
import aioredis
from .migrations_init import cfg
from .database import SessionLocal
from . import crud
from loguru import logger

async def handle_msg(msg):
    try:
        payload = json.loads(msg)
    except Exception:
        return
    user_id = payload.get("user_id")
    genre_id = payload.get("genre_id")
    if not user_id:
        return
    if not genre_id:
        genre_id = str(payload.get("title_id", "0"))
    db = SessionLocal()
    try:
        crud.create_or_update_profile(db, user_id, {str(genre_id): 1})
        logger.info("profile updated for user {}", user_id)
    except Exception as e:
        logger.exception("fail update profile: {}", e)
    finally:
        db.close()

async def reader():
    redis = aioredis.from_url(cfg.REDIS_URL)
    pubsub = redis.pubsub()
    await pubsub.subscribe("channel:views")
    logger.info("subscribed to channel:views")
    async for msg in pubsub.listen():
        if msg and msg.get("type") == "message":
            data = msg.get("data")
            if isinstance(data, bytes):
                data = data.decode()
            await handle_msg(data)

def start_worker_loop():
    asyncio.run(reader())

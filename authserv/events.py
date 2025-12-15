import os
import json
import pika
import logging
from pika.exceptions import AMQPConnectionError, StreamLostError

log = logging.getLogger(__name__)


def _rabbit_params(default_host="172.28.227.144"):
    url = os.getenv("RABBIT_URL")
    if url:
        params = pika.URLParameters(url)
    else:
        user = os.getenv("RABBIT_USER", "mult")
        password = os.getenv("RABBIT_PASS", "qwerty123")
        host = os.getenv("RABBIT_HOST", default_host)
        port = int(os.getenv("RABBIT_PORT", "5672"))
        vhost = os.getenv("RABBIT_VHOST", "/")

        creds = pika.PlainCredentials(user, password)
        params = pika.ConnectionParameters(
            host=host,
            port=port,
            virtual_host=vhost,
            credentials=creds,
        )

    # единые тайминги
    params.heartbeat = 60
    params.blocked_connection_timeout = 30
    params.socket_timeout = 5
    params.connection_attempts = 3

    return params


def emit_genre_event(user_id: int, genres: list[int]):
    """
    Event:
    {
        "uid": 4,
        "genres": [1, 6, 7]
    }
    """
    try:
        conn = pika.BlockingConnection(_rabbit_params())
        ch = conn.channel()

        # ВАЖНО: очередь должна объявляться одинаково у producer и consumer
        ch.queue_declare(queue="genre_updates", durable=False)

        payload = {
            "uid": int(user_id),
            "genres": [int(g) for g in genres],
        }

        ch.basic_publish(
            exchange="",
            routing_key="genre_updates",
            body=json.dumps(payload),
            properties=pika.BasicProperties(
                content_type="application/json"
            )
        )

        log.info(
            "Emitted genre event: user=%s genres=%s",
            user_id, genres
        )

        conn.close()

    except (AMQPConnectionError, StreamLostError) as e:
        log.error("RabbitMQ unavailable, genre event not sent: %s", e)

    except Exception:
        log.exception("Unexpected error while emitting genre event")

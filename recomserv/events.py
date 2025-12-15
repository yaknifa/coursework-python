import time
import logging
import pika
import os
import json
from pika.exceptions import AMQPConnectionError, StreamLostError

log = logging.getLogger(__name__)

user_genres: dict[int, list[int]] = {}
cartoons: list[dict] = []


def consume(retry_delay=5):
    while True:
        try:
            url = os.getenv("RABBIT_URL")
            if url:
                params = pika.URLParameters(url)
            else:
                user = os.getenv("RABBIT_USER", "mult")
                password = os.getenv("RABBIT_PASS", "qwerty123")
                host = os.getenv("RABBIT_HOST", "172.28.227.144")
                port = int(os.getenv("RABBIT_PORT", "5672"))
                vhost = os.getenv("RABBIT_VHOST", "/")
                creds = pika.PlainCredentials(user, password)
                params = pika.ConnectionParameters(
                    host=host,
                    port=port,
                    virtual_host=vhost,
                    credentials=creds
                )

            conn = pika.BlockingConnection(params)
            ch = conn.channel()

            ch.queue_declare(queue="genre_updates", durable=False)
            ch.queue_declare(queue="cartoon_updates", durable=False)

            log.warning("RabbitMQ подключён")

            def on_genre(ch, method, props, body):
                data = json.loads(body)
                uid = int(data["uid"])
                genres = [int(g) for g in data.get("genres", [])]
                user_genres[uid] = genres
                log.info("User %s genres updated: %s", uid, genres)

            def on_cartoon(ch, method, props, body):
                data = json.loads(body)

                if "id" not in data:
                    log.warning("Cartoon without id ignored: %s", data)
                    return

                cartoons.append(data)

            ch.basic_consume(
                queue="genre_updates",
                on_message_callback=on_genre,
                auto_ack=True
            )
            ch.basic_consume(
                queue="cartoon_updates",
                on_message_callback=on_cartoon,
                auto_ack=True
            )

            ch.start_consuming()

        except (AMQPConnectionError, StreamLostError):
            time.sleep(retry_delay)

        except Exception:
            time.sleep(retry_delay)

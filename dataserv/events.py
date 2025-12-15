import os
import pika, json, logging
from pika.exceptions import AMQPConnectionError, StreamLostError

log = logging.getLogger(__name__)


def _rabbit_params(default_host="172.28.227.144"):
    url = os.getenv("RABBIT_URL")
    if url:
        return pika.URLParameters(url)

    user = os.getenv("RABBIT_USER", "mult")
    password = os.getenv("RABBIT_PASS", "qwerty123")
    host = os.getenv("RABBIT_HOST", default_host)
    port = os.getenv("RABBIT_PORT", "5672")
    vhost = os.getenv("RABBIT_VHOST", "/")
    creds = pika.PlainCredentials(user, password)
    return pika.ConnectionParameters(host=host, port=int(port), virtual_host=vhost, credentials=creds)


def emit_cartoon_event(cartoon):
    try:
        params = _rabbit_params()
        conn = pika.BlockingConnection(params)
        ch = conn.channel()
        ch.queue_declare(queue="cartoon_updates", durable=False)

        ch.basic_publish(
            exchange="",
            routing_key="cartoon_updates",
            body=json.dumps(cartoon),
            properties=pika.BasicProperties(
                content_type="application/json"
            )
        )
        conn.close()

    except (AMQPConnectionError, StreamLostError) as e:
        log.warning("Failed to publish cartoon event: %s", e)
    except Exception:
        log.exception("Unexpected error while publishing cartoon event")

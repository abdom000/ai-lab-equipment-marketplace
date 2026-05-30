import json
import logging
from datetime import datetime
from typing import Any

from app.core.config import settings
from app.models.booking import Booking

logger = logging.getLogger(__name__)


def publish_booking_created(booking: Booking) -> None:
    event = {
        "event_type": "booking_created",
        "booking_id": booking.id,
        "user_id": booking.user_id,
        "equipment_id": booking.equipment_id,
        "status": booking.status,
        "created_at": booking.created_at,
    }
    _publish_event(settings.kafka_booking_events_topic, event)


def _publish_event(topic: str, event: dict[str, Any]) -> None:
    try:
        from kafka import KafkaProducer

        producer = KafkaProducer(
            bootstrap_servers=settings.kafka_bootstrap_servers,
            value_serializer=lambda value: json.dumps(value, default=_json_default).encode(
                "utf-8"
            ),
            request_timeout_ms=2000,
            api_version_auto_timeout_ms=2000,
        )
        producer.send(topic, event).get(timeout=2)
        producer.close(timeout=2)
    except Exception:
        logger.exception("Failed to publish Kafka event to topic %s.", topic)


def _json_default(value: Any) -> str:
    if isinstance(value, datetime):
        return value.isoformat()
    return str(value)

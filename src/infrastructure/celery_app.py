from celery import Celery
from celery.signals import worker_init, beat_init
from src.config import settings
from src.infrastructure.logging_config import configure_logging

@worker_init.connect
@beat_init.connect
def setup_logging(conf=None, **kwargs):
    configure_logging()

celery_app = Celery(
    "dlware",
    broker=settings.CELERY_BROKER_URL or settings.REDIS_URL,
    backend=settings.CELERY_RESULT_BACKEND or settings.REDIS_URL,
    include=["src.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes
    beat_schedule={
        "poll-outbox-every-30-seconds": {
            "task": "src.tasks.poll_outbox_task",
            "schedule": 30.0,
        },
    },
)

if __name__ == "__main__":
    celery_app.start()

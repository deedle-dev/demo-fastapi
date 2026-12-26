import os

from celery import Celery

queue = Celery("blog", broker=os.environ["REDIS_URL"])

queue.conf.update(task_serializer="pickle", accept_content=["pickle", "json"])


@queue.task
def send_digest(user_id: int) -> None:
    ...

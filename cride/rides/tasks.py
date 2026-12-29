"""Rides async tasks and their schedule."""

import logging

from celery import shared_task
from celery.schedules import crontab

from config.celery_app import app
from cride.rides import services

logger = logging.getLogger(__name__)


@shared_task
def finish_arrived_rides() -> None:
    """Idempotent: a late or repeated run catches up on everything pending."""
    logger.info("finished_rides=%s", services.rides_finish_arrived())


@app.on_after_finalize.connect
def setup_periodic_tasks(sender, **kwargs):
    sender.add_periodic_task(
        crontab(),
        finish_arrived_rides.s(),
        name="finish-arrived-rides",
    )

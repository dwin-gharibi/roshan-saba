from celery import shared_task
import logging
logger = logging.getLogger(__name__)


@shared_task
def fetch_news_task():
    logger.info(">>> Celery task started temp ......")

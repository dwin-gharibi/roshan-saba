from celery import shared_task
import logging
logger = logging.getLogger(__name__)

from .scraper.scraper import scrape_zoomit_archive
from .models import News
from .serializers import NewsSerializer
from hashlib import sha256


@shared_task
def fetch_news_task():
    logger.info(">>> Celery task started temp ......")

    scraped_items = scrape_zoomit_archive()

    for item in scraped_items:
        text_hash = sha256(item['content'].encode('utf-8')).hexdigest()
        item['hash'] = text_hash

        if 'source' not in item or not isinstance(item['source'], dict):
            item['source'] = {
                "name": "Zoomit",
                "website": "https://www.zoomit.ir"
            }
        else:
            item['source'].setdefault('name', "Zoomit")
            item['source'].setdefault('website', "https://www.zoomit.ir")

        if 'tags' not in item or not isinstance(item['tags'], list):
            item['tags'] = []
        else:
            item['tags'] = [{'name': tag} if isinstance(tag, str) else tag for tag in item['tags']]


        existing_news = News.objects.filter(title=item['title']).first()

        if not existing_news:
            serializer = NewsSerializer(data=item)
            if serializer.is_valid():
                serializer.save()
            else:
                logger.error(f"Invalid data for new News: {serializer.errors}")
        else:
            existing_hash = sha256(existing_news.content.encode('utf-8')).hexdigest()
            if existing_hash != text_hash:
                serializer = NewsSerializer(existing_news, data=item)
                if serializer.is_valid():
                    serializer.save()
                else:
                    logger.error(f"Invalid data on update News: {serializer.errors}")

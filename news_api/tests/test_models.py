from django.test import TestCase
from news_api.models import Tags, Sources, News
from faker import Faker

fake = Faker()

class ModelsTestCase(TestCase):
    def setUp(self):
        self.source = Sources.objects.create(name=fake.company(), website=fake.url())
        self.tag1 = Tags.objects.create(name="unique-tag")
        self.news = News.objects.create(
            title=fake.sentence(),
            content=fake.text(),
            source=self.source
        )
        self.news.tags.add(self.tag1)

    def test_news_created_successfully(self):
        self.assertEqual(News.objects.count(), 1)
        self.assertEqual(self.news.source, self.source)

    def test_tags_uniqueness(self):
        with self.assertRaises(Exception):
            Tags.objects.create(name="unique-tag")

    def test_cascade_delete_source_deletes_news(self):
        self.source.delete()
        self.assertEqual(News.objects.count(), 0)

    def test_many_to_many_tags(self):
        tag2 = Tags.objects.create(name="tech")
        self.news.tags.add(tag2)
        self.assertEqual(self.news.tags.count(), 2)

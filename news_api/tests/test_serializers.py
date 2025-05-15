from django.test import TestCase
from news_api.serializers import NewsSerializer
from news_api.models import News, Tags, Sources
from faker import Faker
from rest_framework.exceptions import ValidationError

fake = Faker()

class SerializerTestCase(TestCase):
    def setUp(self):
        self.source = Sources.objects.create(name=fake.company(), website=fake.url())
        self.tag1 = Tags.objects.create(name=fake.unique.word())
        self.tag2 = Tags.objects.create(name=fake.unique.word())

    def test_create_news_with_new_tags_and_source(self):
        data = {
            "title": fake.sentence(),
            "content": fake.text(),
            "source": {"name": "New Saba Source", "website": "https://www.roshan-ai.ir"},
            "tags": [{"name": "roshanai"}, {"name": "local"}]
        }
        serializer = NewsSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        news = serializer.save()
        self.assertEqual(news.tags.count(), 2)
        self.assertEqual(news.source.name, "New Saba Source")

    def test_create_news_with_existing_tags_and_source(self):
        data = {
            "title": fake.sentence(),
            "content": fake.text(),
            "source": {"name": self.source.name, "website": self.source.website},
            "tags": [{"name": self.tag1.name}, {"name": self.tag2.name}]
        }
        serializer = NewsSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        news = serializer.save()
        self.assertEqual(news.tags.count(), 2)
        self.assertEqual(news.source.name, self.source.name)

    def test_create_news_with_duplicate_tags(self):
        data = {
            "title": fake.sentence(),
            "content": fake.text(),
            "source": {"name": fake.company(), "website": fake.url()},
            "tags": [{"name": "ai"}, {"name": "ai"}]
        }
        serializer = NewsSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        news = serializer.save()
        self.assertEqual(news.tags.count(), 1)

    def test_update_news_replaces_tags(self):
        news = News.objects.create(
            title="Original",
            content="Original content.",
            source=self.source
        )
        news.tags.add(self.tag1)

        new_tag = Tags.objects.create(name="updated")
        update_data = {
            "title": "Updated Title",
            "content": "Updated content",
            "source": {"name": self.source.name, "website": self.source.website},
            "tags": [{"name": "updated"}]
        }
        serializer = NewsSerializer(news, data=update_data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        updated_news = serializer.save()
        self.assertEqual(updated_news.title, "Updated Title")
        self.assertEqual(updated_news.tags.count(), 1)
        self.assertEqual(updated_news.tags.first().name, "updated")

    def test_invalid_serializer_missing_fields(self):
        invalid_data = {
            "content": "Missing title and source",
            "tags": []
        }
        serializer = NewsSerializer(data=invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)
        self.assertIn('source', serializer.errors)

    def test_invalid_url_in_source(self):
        data = {
            "title": "Invalid URL Test",
            "content": "Testing bad URL",
            "source": {"name": "Bad Source", "website": "invalid-url"},
            "tags": [{"name": "error"}]
        }
        serializer = NewsSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('website', serializer.errors['source'])

    def test_blank_title(self):
        data = {
            "title": "",
            "content": "Valid content",
            "source": {"name": "Test Source", "website": "https://valid.com"},
            "tags": [{"name": "blank-title"}]
        }
        serializer = NewsSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('title', serializer.errors)

    def test_tag_name_uniqueness(self):
        Tags.objects.create(name="unique-tag")
        with self.assertRaises(Exception):
            Tags.objects.create(name="unique-tag")

    def test_duplicate_source_get_or_create(self):
        initial_count = Sources.objects.count()
        data = {
            "title": fake.sentence(),
            "content": fake.text(),
            "source": {"name": self.source.name, "website": self.source.website},
            "tags": [{"name": "existing-tag"}]
        }
        serializer = NewsSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        news = serializer.save()
        self.assertEqual(Sources.objects.count(), initial_count)

    def test_create_news_without_tags(self):
        data = {
            "title": "No Tags",
            "content": "Just testing",
            "source": {"name": "NoTagSource", "website": "https://example.com"},
            "tags": []
        }
        serializer = NewsSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        news = serializer.save()
        self.assertEqual(news.tags.count(), 0)

    def test_create_news_with_multiple_new_tags(self):
        tags = [{"name": fake.unique.word()} for _ in range(5)]
        data = {
            "title": fake.sentence(),
            "content": fake.text(),
            "source": {"name": "MultiTagSource", "website": "https://multitag.com"},
            "tags": tags
        }
        serializer = NewsSerializer(data=data)
        self.assertTrue(serializer.is_valid())
        news = serializer.save()
        self.assertEqual(news.tags.count(), 5)

    def test_tag_str_representation(self):
        tag = Tags.objects.create(name="str-tag")
        self.assertEqual(str(tag), "str-tag")

    def test_source_str_representation(self):
        source = Sources.objects.create(name="str-source", website="https://x.com")
        self.assertEqual(str(source), "str-source")

    def test_news_str_representation(self):
        news = News.objects.create(title="Test News", content="Some content", source=self.source)
        self.assertEqual(str(news), "Test News")

from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse
from news_api.models import News, Tags, Sources
from faker import Faker

fake = Faker()

class NewsViewTestCase(APITestCase):
    def setUp(self):
        self.tag1 = Tags.objects.create(name="science")
        self.tag2 = Tags.objects.create(name="health")
        self.source = Sources.objects.create(name="BBC", website="https://bbc.com")

        self.news = News.objects.create(
            title="Initial Title",
            content="Initial Content",
            source=self.source
        )
        self.news.tags.set([self.tag1])

    def test_get_news_list(self):
        url = reverse('news-list')
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data), 1)

    def test_create_news(self):
        url = reverse('news-list')
        data = {
            "title": fake.sentence(),
            "content": fake.text(),
            "source": {"name": "Roshan", "website": "https://roshan-ai.ir"},
            "tags": [{"name": "ai"}, {"name": "software"}]
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(News.objects.last().title, data["title"])

    def test_invalid_create_news(self):
        url = reverse('news-list')
        data = {
            "title": "",
            "content": "Test content",
            "source": {"name": "", "website": "invalid-url"},
            "tags": []
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_update_news_put(self):
        url = reverse('news-detail', kwargs={'pk': self.news.id})
        data = {
            "title": "Updated Title",
            "content": "Updated Content",
            "source": {"name": self.source.name, "website": self.source.website},
            "tags": [{"name": self.tag2.name}]
        }
        response = self.client.put(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Updated Title")

    def test_partial_update_patch(self):
        url = reverse('news-detail', kwargs={'pk': self.news.id})
        response = self.client.patch(url, {"title": "Patched Title"}, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Patched Title")

    def test_delete_news(self):
        url = reverse('news-detail', kwargs={'pk': self.news.id})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(News.objects.count(), 0)

    def test_duplicate_tags_are_not_created(self):
        url = reverse('news-list')
        data = {
            "title": "Test Duplicate Tags",
            "content": "Tag test",
            "source": {"name": self.source.name, "website": self.source.website},
            "tags": [{"name": "science"}, {"name": "science"}]
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(News.objects.last().tags.count(), 1)

    def test_ordering_news_by_created_at(self):
        News.objects.create(title="Older", content="...", source=self.source)
        url = reverse('news-list')
        response = self.client.get(url)
        self.assertTrue(response.data[0]['created_at'] > response.data[1]['created_at'])

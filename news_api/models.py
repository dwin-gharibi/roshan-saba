from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower

class Sources(models.Model):
    name = models.CharField(max_length=100, db_index=True)
    website = models.URLField(blank=True)

    def __str__(self):
        return self.name

class Tags(models.Model):
    name = models.CharField(max_length=50, unique=True, db_index=True)

    class Meta:
        constraints = [
            UniqueConstraint(Lower('name'), name='unique_lower_name')
        ]


    def __str__(self):
        return self.name

class News(models.Model):
    title = models.CharField(max_length=20000, db_index=True)
    content = models.TextField()
    source = models.ForeignKey(Sources, on_delete=models.CASCADE, related_name='news')
    tags = models.ManyToManyField(Tags, related_name='news')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title
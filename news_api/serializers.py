from rest_framework import serializers
from .models import News, Tag, Source

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['name']

class SourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Source
        fields = ['name', 'website']

class NewsSerializer(serializers.ModelSerializer):
    tags = TagSerializer(many=True)
    source = SourceSerializer()

    class Meta:
        model = News
        fields = ['id', 'title', 'content', 'tags', 'source', 'created_at', 'updated_at']
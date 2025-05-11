from rest_framework import serializers
from .models import News, Tag, Source

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ['name']
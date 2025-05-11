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

    def create(self, validated_data):
        tags_data = validated_data.pop('tags')
        source_data = validated_data.pop('source')
        
        source, _ = Source.objects.get_or_create(
            name=source_data['name'],
            defaults={'website': source_data.get('website', '')}
        )
        
        news = News.objects.create(
            title=validated_data['title'],
            content=validated_data['content'],
            source=source
        )
        
        for tag_data in tags_data:
            tag, _ = Tag.objects.get_or_create(
                name=tag_data['name']
            )
            news.tags.add(tag)
        
        return news
    
    def update(self, instance, validated_data):
        tags_data = validated_data.pop('tags', None)
        source_data = validated_data.pop('source', None)
        
        instance.title = validated_data.get('title', instance.title)
        instance.content = validated_data.get('content', instance.content)
        
        if source_data:
            source = Source.objects.get_or_create(
                name=source_data['name'],
                defaults={'website': source_data.get('website', '')}
            )
            instance.source = source
        
        if tags_data is not None:
            instance.tags.clear()
            for tag_data in tags_data:
                tag = Tag.objects.get_or_create(
                    name=tag_data['name']
                )
                instance.tags.add(tag)
        
        instance.save()
        return instance
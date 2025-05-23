from rest_framework import serializers
from .models import News, Tags, Sources

class TagsSerializer(serializers.Serializer):
    name = serializers.CharField(max_length=50)

    def create(self, validated_data):
        return Tags.objects.create(**validated_data)

    def update(self, instance, validated_data):
        instance.name = validated_data.get('name', instance.name)
        instance.save()
        return instance


class SourcesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sources
        fields = ['name', 'website']

class NewsSerializer(serializers.ModelSerializer):
    tags = TagsSerializer(many=True)
    source = SourcesSerializer()

    class Meta:
        model = News
        fields = ['id', 'title', 'content', 'tags', 'source', 'created_at', 'updated_at']

    def create(self, validated_data):
        tags_data = validated_data.pop('tags')
        source_data = validated_data.pop('source')
        
        source, _ = Sources.objects.get_or_create(
            name=source_data['name'],
            defaults={'website': source_data.get('website', '')}
        )
        
        news = News.objects.create(
            title=validated_data['title'],
            content=validated_data['content'],
            source=source
        )
        
        for tag_data in tags_data:
            tag, _ = Tags.objects.get_or_create(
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
            source, _ = Sources.objects.get_or_create(
                name=source_data['name'],
                defaults={'website': source_data.get('website', '')}
            )
            instance.source = source
        
        if tags_data is not None:
            instance.tags.clear()
            for tag_data in tags_data:
                tag, _ = Tags.objects.get_or_create(
                    name=tag_data['name']
                )
                instance.tags.add(tag)
        
        instance.save()
        return instance
import django_filters
from django.db.models import Q
from .models import News

class NewsFilter(django_filters.FilterSet):
    tags = django_filters.CharFilter(
        field_name='tags__name',
        lookup_expr='iexact',
        method='filter_tags'
    )
    
    contains = django_filters.CharFilter(method='filter_contains', field_name='contains__word')
    
    not_contains = django_filters.CharFilter(method='filter_not_contains', field_name='not_contains__word')

    class Meta:
        model = News
        fields = []

    def filter_tags(self, queryset, name, value):
        tag_names = value.split(',')
        return queryset.filter(tags__name__in=tag_names).distinct()

    def filter_contains(self, queryset, name, value):
        words = value.split(',')
        q_objects = Q()
        for word in words:
            q_objects |= Q(title__icontains=word) | Q(content__icontains=word)
        return queryset.filter(q_objects)

    def filter_not_contains(self, queryset, name, value):
        words = value.split(',')
        q_objects = Q()
        for word in words:
            q_objects &= ~Q(title__icontains=word) & ~Q(content__icontains=word)
        return queryset.filter(q_objects)
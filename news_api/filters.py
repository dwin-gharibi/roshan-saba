import django_filters
from django.db.models import Q
from .models import News

class NewsFilter(django_filters.FilterSet):
    tags = django_filters.CharFilter(
        field_name='tags__name',
        lookup_expr='iexact',
        method='filter_tags'
    )
    
    contains = django_filters.CharFilter(method='filter_contains')
    
    not_contains = django_filters.CharFilter(method='filter_not_contains')

    class Meta:
        model = News
        fields = []

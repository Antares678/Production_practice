from django.contrib.gis.db.models.functions import Area, Transform
from django.contrib.gis.geos import Point
from django.db.models import FloatField, ExpressionWrapper
import django_filters
from .models import Building


class BuildingFilter(django_filters.FilterSet):
    min_area = django_filters.NumberFilter(method='filter_min_area')
    max_area = django_filters.NumberFilter(method='filter_max_area')
    lon = django_filters.NumberFilter(method='filter_by_distance')
    lat = django_filters.NumberFilter(method='filter_by_distance')
    radius = django_filters.NumberFilter(method='filter_by_distance')

    class Meta:
        model = Building
        fields = []

    def filter_min_area(self, queryset, name, value):
        return queryset.annotate(
            area_m2=ExpressionWrapper(
                Area(Transform('geom', 3857)),
                output_field=FloatField()
            )
        ).filter(area_m2__gte=float(value))

    def filter_max_area(self, queryset, name, value):
        return queryset.annotate(
            area_m2=ExpressionWrapper(
                Area(Transform('geom', 3857)),
                output_field=FloatField()
            )
        ).filter(area_m2__lte=float(value))

    def filter_by_distance(self, queryset, name, value):
        lon = self.data.get('lon')
        lat = self.data.get('lat')
        radius = self.data.get('radius')

        if not all([lon, lat, radius]):
            return queryset

        point = Point(float(lon), float(lat), srid=4326)
        point_3857 = point.transform(3857, clone=True)

        return queryset.annotate(
            geom_3857=Transform('geom', 3857)
        ).filter(geom_3857__dwithin=(point_3857, float(radius)))
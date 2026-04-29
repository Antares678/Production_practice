from django.contrib.gis.db.models.functions import Area, Transform
from django.contrib.gis.geos import Point
from django.db.models import FloatField, ExpressionWrapper
from django.contrib.gis.measure import Area as MeasureArea
import django_filters
from rest_framework.exceptions import ValidationError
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

    def _validate_area(self, value):
        if float(value) < 0:
            raise ValidationError('Площадь не может быть отрицательной.')

    def _validate_distance_params(self, lon, lat, radius):
        try:
            lon, lat, radius = float(lon), float(lat), float(radius)
        except (TypeError, ValueError):
            raise ValidationError('Параметры lon, lat, radius должны быть числами.')
        if not (-180 <= lon <= 180):
            raise ValidationError('Долгота должна быть в диапазоне от -180 до 180.')
        if not (-90 <= lat <= 90):
            raise ValidationError('Широта должна быть в диапазоне от -90 до 90.')
        if radius <= 0:
            raise ValidationError('Радиус должен быть положительным числом.')
        return lon, lat, radius

    def filter_min_area(self, queryset, name, value):
        self._validate_area(value)
        return queryset.annotate(
            area_m2=ExpressionWrapper(
                Area(Transform('geom', 32637)),
                output_field=FloatField()
            )
        ).filter(area_m2__gte=float(value))

    def filter_max_area(self, queryset, name, value):
        self._validate_area(value)
        return queryset.annotate(
            area_m2=ExpressionWrapper(
                Area(Transform('geom', 32637)),
                output_field=FloatField()
            )
        ).filter(area_m2__lte=float(value))

    def filter_by_distance(self, queryset, name, value):
        lon = self.data.get('lon')
        lat = self.data.get('lat')
        radius = self.data.get('radius')

        if not all([lon, lat, radius]):
            return queryset

        lon, lat, radius = self._validate_distance_params(lon, lat, radius)
        point = Point(lon, lat, srid=4326)
        point_32637 = point.transform(32637, clone=True)

        return queryset.annotate(
            geom_32637=Transform('geom', 32637)
        ).filter(geom_32637__dwithin=(point_32637, radius))
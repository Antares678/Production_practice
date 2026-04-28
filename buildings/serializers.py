from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer
from django.contrib.gis.geos import GEOSException
from .models import Building


class BuildingSerializer(GeoFeatureModelSerializer):
    class Meta:
        model = Building
        geo_field = 'geom'
        fields = ['id', 'address', 'geom']

    def validate_geom(self, value):
        if value is None:
            raise serializers.ValidationError('Геометрия не может быть пустой.')
        try:
            if not value.valid:
                raise serializers.ValidationError(
                    f'Геометрия невалидна: {value.valid_reason}'
                )
        except GEOSException as e:
            raise serializers.ValidationError(f'Ошибка геометрии: {e}')
        return value
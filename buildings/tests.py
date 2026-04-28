from django.test import TestCase
from django.contrib.gis.geos import Polygon
from rest_framework.test import APIClient
from .models import Building


class BuildingFilterTestCase(TestCase):
    def setUp(self):
        self.client = APIClient()

        # Маленькое здание ~100м² в центре Москвы
        self.small = Building.objects.create(
            address='Малое здание',
            geom=Polygon((
                (37.6170, 55.7520),
                (37.6171, 55.7520),
                (37.6171, 55.7521),
                (37.6170, 55.7521),
                (37.6170, 55.7520),
            ), srid=4326)
        )

        # Большое здание ~10000м²
        self.large = Building.objects.create(
            address='Большое здание',
            geom=Polygon((
                (37.6200, 55.7550),
                (37.6210, 55.7550),
                (37.6210, 55.7560),
                (37.6200, 55.7560),
                (37.6200, 55.7550),
            ), srid=4326)
        )

    def test_filter_min_area(self):
        response = self.client.get('/api/buildings/', {'min_area': 5000})
        ids = [f['id'] for f in response.data['features']]
        self.assertIn(self.large.id, ids)
        self.assertNotIn(self.small.id, ids)

    def test_filter_max_area(self):
        response = self.client.get('/api/buildings/', {'max_area': 5000})
        ids = [f['id'] for f in response.data['features']]
        self.assertIn(self.small.id, ids)
        self.assertNotIn(self.large.id, ids)

    def test_filter_by_distance(self):
        # Точка рядом с малым зданием
        response = self.client.get('/api/buildings/', {
            'lon': 37.6170,
            'lat': 55.7520,
            'radius': 100,
        })
        ids = [f['id'] for f in response.data['features']]
        self.assertIn(self.small.id, ids)
        self.assertNotIn(self.large.id, ids)

    def test_filter_by_distance_large_radius(self):
        # Большой радиус — оба здания попадают
        response = self.client.get('/api/buildings/', {
            'lon': 37.6170,
            'lat': 55.7520,
            'radius': 10000,
        })
        ids = [f['id'] for f in response.data['features']]
        self.assertIn(self.small.id, ids)
        self.assertIn(self.large.id, ids)
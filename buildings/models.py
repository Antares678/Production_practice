from django.contrib.gis.db import models

class Building(models.Model):
    address = models.CharField(max_length=255)
    geom = models.PolygonField(srid=4326)

    class Meta:
        verbose_name = 'Здание'
        verbose_name_plural = 'Здания'

    def __str__(self):
        return self.address
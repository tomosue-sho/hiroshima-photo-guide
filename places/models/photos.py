
from django.db import models
from fractions import Fraction

from .locations import Location


class Photo(models.Model):
    location = models.ForeignKey(
        Location,
        on_delete=models.CASCADE,
        related_name='photos'
    )

    # Photo Exhibition
    is_featured = models.BooleanField(
        default=False,
        db_index=True,
    )

    exhibition_order = models.PositiveIntegerField(
        default=0,
    )

    image = models.ImageField(upload_to='locations/')

    image_large = models.ImageField(
        upload_to="locations/large/",
        blank=True,
        null=True
    )

    image_medium = models.ImageField(
        upload_to="locations/medium/",
        blank=True,
        null=True
    )

    image_thumb = models.ImageField(
        upload_to="locations/thumb/",
        blank=True,
        null=True
    )

    caption = models.CharField(max_length=200, blank=True)
    camera = models.CharField(max_length=100, blank=True)
    lens = models.CharField(max_length=100, blank=True)
    film = models.CharField(max_length=100, blank=True)
    iso = models.CharField(max_length=50, blank=True)
    aperture = models.CharField(max_length=50, blank=True)
    shutter_speed = models.CharField(max_length=50, blank=True)
    focal_length = models.CharField(max_length=50, blank=True)

    processing_status = models.CharField(
        max_length=20,
        choices=[
            ("pending", "Pending"),
            ("processing", "Processing"),
            ("completed", "Completed"),
            ("failed", "Failed"),
        ],
        default="pending",
        db_index=True,
    )

    processing_error = models.TextField(
        blank=True,
        null=True,
    )

    def formatted_aperture(self):
        try:
            return round(float(Fraction(self.aperture)), 1)
        except:
            return self.aperture

    def formatted_focal_length(self):
        try:
            return round(float(Fraction(self.focal_length)))
        except:
            return self.focal_length

    def __str__(self):
        return f"{self.location.name} Photo"

    class Meta:
        ordering = ["id"]

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

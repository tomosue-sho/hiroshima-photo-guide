
from django.db import models
from django.utils import timezone


class Tag(models.Model):
    name = models.CharField(max_length=100)
    name_ja = models.CharField(max_length=100, blank=True)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        if self.name_ja:
            return f"{self.name} / {self.name_ja}"
        return self.name


class Area(models.Model):
    COLLECTION_CHOICES = [
        ("hiroshima", "Hiroshima"),
        ("japan", "Japan"),
    ]

    collection = models.CharField(
        max_length=20,
        choices=COLLECTION_CHOICES,
        default="hiroshima",
        db_index=True,
    )

    country = models.CharField(
        max_length=100,
        default="Japan",
        db_index=True,
    )

    name = models.CharField(max_length=100)

    image = models.ImageField(
        upload_to="areas/",
        blank=True,
        null=True,
    )

    image_large = models.ImageField(
        upload_to="areas/large/",
        blank=True,
        null=True,
    )

    image_medium = models.ImageField(
        upload_to="areas/medium/",
        blank=True,
        null=True,
    )

    image_thumb = models.ImageField(
        upload_to="areas/thumb/",
        blank=True,
        null=True,
    )

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Location(models.Model):
    area = models.ForeignKey(
        Area,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="locations",
    )

    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name="locations",
    )

    name = models.CharField(max_length=200)

    added_at = models.DateTimeField(
        default=timezone.now,
        null=True,
    )

    description = models.TextField(
        verbose_name="Description (English)",
    )

    description_ja = models.TextField(
        blank=True,
        verbose_name="Description (Japanese)",
    )

    address = models.CharField(max_length=300)

    latitude = models.FloatField(
        blank=True,
        null=True,
    )

    longitude = models.FloatField(
        blank=True,
        null=True,
    )

    image = models.ImageField(
        upload_to="locations/",
        blank=True,
        null=True,
    )

    image_large = models.ImageField(
        upload_to="locations/large/",
        blank=True,
        null=True,
    )

    image_medium = models.ImageField(
        upload_to="locations/medium/",
        blank=True,
        null=True,
    )

    image_thumb = models.ImageField(
        upload_to="locations/thumb/",
        blank=True,
        null=True,
    )

    youtube_url = models.URLField(
        blank=True,
        null=True,
    )

    def get_youtube_embed_url(self):
        if not self.youtube_url:
            return None

        url = self.youtube_url.strip()

        if "youtu.be/" in url:
            video_id = url.split("youtu.be/")[-1].split("?")[0]
            return f"https://www.youtube.com/embed/{video_id}"

        if "watch?v=" in url:
            video_id = url.split("watch?v=")[-1].split("&")[0]
            return f"https://www.youtube.com/embed/{video_id}"

        if "shorts/" in url:
            video_id = url.split("shorts/")[-1].split("?")[0]
            return f"https://www.youtube.com/embed/{video_id}"

        if "embed" in url:
            return url

        return None

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


from django.db import models
from django.utils import timezone


class JournalArticle(models.Model):
    dam_lake = models.ForeignKey(
        "DamLake",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
        related_name="journal_articles",
        verbose_name="ダム湖百選",
    )

    title = models.CharField(
        max_length=200
    )

    slug = models.SlugField(
        unique=True
    )

    date = models.DateField(
        default=timezone.now
    )

    body = models.TextField()

    image = models.ImageField(
        upload_to="journal/",
        blank=True,
        null=True,
    )

    image_large = models.ImageField(
        upload_to="journal/large/",
        blank=True,
        null=True,
    )

    image_medium = models.ImageField(
        upload_to="journal/medium/",
        blank=True,
        null=True,
    )

    image_thumb = models.ImageField(
        upload_to="journal/thumb/",
        blank=True,
        null=True,
    )

    is_published = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = [
            "-date",
            "-id",
        ]

    def __str__(self):
        return self.title


class JournalImage(models.Model):
    article = models.ForeignKey(
        JournalArticle,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image = models.ImageField(
        upload_to="journal/",
    )

    image_large = models.ImageField(
        upload_to="journal/large/",
        blank=True,
        null=True,
    )

    image_medium = models.ImageField(
        upload_to="journal/medium/",
        blank=True,
        null=True,
    )

    image_thumb = models.ImageField(
        upload_to="journal/thumb/",
        blank=True,
        null=True,
    )

    caption = models.CharField(
        max_length=200,
        blank=True,
    )

    order = models.PositiveIntegerField(
        default=0,
    )

    class Meta:
        ordering = [
            "order",
            "id",
        ]

    def __str__(self):
        return f"{self.article.title} - Image {self.id}"

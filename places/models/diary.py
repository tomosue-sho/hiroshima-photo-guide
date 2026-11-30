
from django.db import models
from django.utils import timezone
from ..image_utils import (
    create_webp_variant,
    build_variant_filename,
)


class DiaryPost(models.Model):

    title = models.CharField(
        max_length=200
    )

    slug = models.SlugField(
        unique=True
    )

    excerpt = models.TextField(
        blank=True
    )

    body = models.TextField()

    image = models.ImageField(
        upload_to="diary/",
        blank=True,
        null=True,
    )

    image_medium = models.ImageField(
        upload_to="diary/medium/",
        blank=True,
        null=True,
    )

    published_at = models.DateTimeField(
        default=timezone.now
    )

    is_published = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["-published_at"]

    def save(self, *args, **kwargs):

        old_image_name = None

        if self.pk:
            try:
                old = DiaryPost.objects.get(pk=self.pk)
                old_image_name = old.image.name
            except DiaryPost.DoesNotExist:
                pass

        super().save(*args, **kwargs)

        if not self.image:
            return

        image_changed = old_image_name != self.image.name

        should_generate = (
            image_changed
            or not self.image_medium
        )

        if not should_generate:
            return

        try:

            medium = create_webp_variant(
                self.image,
                max_width=1200,
                quality=78,
            )

            self.image_medium.save(
                build_variant_filename(
                    self.image.name,
                    "medium",
                ),
                medium,
                save=False,
            )

            super().save(
                update_fields=[
                    "image_medium",
                ]
            )

        except Exception as e:

            print(
                "DIARY IMAGE VARIANT SKIPPED:",
                e
            )

    def __str__(self):
        return self.title


class DiaryPhoto(models.Model):

    post = models.ForeignKey(
        DiaryPost,
        on_delete=models.CASCADE,
        related_name="photos",
    )

    image = models.ImageField(
        upload_to="diary/photos/",
    )

    image_medium = models.ImageField(
        upload_to="diary/photos/medium/",
        blank=True,
        null=True,
    )

    caption = models.TextField(
        blank=True
    )

    order = models.PositiveIntegerField(
        default=0
    )

    class Meta:
        ordering = ["order", "id"]

    def save(self, *args, **kwargs):

        old_image_name = None

        if self.pk:
            try:
                old = DiaryPhoto.objects.get(pk=self.pk)
                old_image_name = old.image.name
            except DiaryPhoto.DoesNotExist:
                pass

        super().save(*args, **kwargs)

        if not self.image:
            return

        image_changed = old_image_name != self.image.name

        should_generate = (
            image_changed
            or not self.image_medium
        )

        if not should_generate:
            return

        try:

            medium = create_webp_variant(
                self.image,
                max_width=1200,
                quality=78,
            )

            self.image_medium.save(
                build_variant_filename(
                    self.image.name,
                    "medium",
                ),
                medium,
                save=False,
            )

            super().save(
                update_fields=[
                    "image_medium",
                ]
            )

        except Exception as e:

            print(
                "DIARY PHOTO IMAGE VARIANT SKIPPED:",
                e,
            )

    def __str__(self):
        return f"{self.post.title} - Photo {self.order}"

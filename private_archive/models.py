from django.db import models

from .storage import PrivateArchiveStorage

class Collection(models.Model):
    name = models.CharField(
        max_length=100,
        verbose_name="カテゴリー名",
    )

    slug = models.SlugField(
        max_length=120,
        unique=True,
        verbose_name="識別名",
    )

    description = models.TextField(
        blank=True,
        verbose_name="説明",
    )

    icon = models.CharField(
        max_length=50,
        blank=True,
        verbose_name="アイコン",
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name="表示順",
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="有効",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "カテゴリー"
        verbose_name_plural = "カテゴリー"

    def __str__(self):
        return self.name

class FieldDefinition(models.Model):

    FIELD_TYPES = [
        ("text", "Text"),
        ("textarea", "Textarea"),
        ("number", "Number"),
        ("date", "Date"),
        ("url", "URL"),
        ("select", "Select"),
        ("multiselect", "Multi-select"),
        ("checkbox", "Checkbox"),
        ("rating", "Rating"),
    ]

    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        related_name="fields",
        verbose_name="カテゴリー",
    )

    name = models.CharField(
        max_length=100,
        verbose_name="項目名",
    )

    key = models.SlugField(
        max_length=100,
        verbose_name="内部識別名",
    )

    field_type = models.CharField(
        max_length=20,
        choices=FIELD_TYPES,
        default="text",
        verbose_name="入力形式",
    )

    options = models.JSONField(
        default=list,
        blank=True,
        verbose_name="選択肢",
    )

    is_required = models.BooleanField(
        default=False,
        verbose_name="必須項目",
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name="表示順",
    )

    is_active = models.BooleanField(
        default=True,
        verbose_name="有効",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "入力項目"
        verbose_name_plural = "入力項目"
        constraints = [
            models.UniqueConstraint(
                fields=["collection", "key"],
                name="unique_field_key_per_collection",
            )
        ]

    def __str__(self):
        return f"{self.collection.name} - {self.name}"

class Entry(models.Model):

    collection = models.ForeignKey(
        Collection,
        on_delete=models.CASCADE,
        related_name="entries",
        verbose_name="カテゴリー",
    )

    title = models.CharField(
        max_length=200,
        verbose_name="タイトル",
    )

    description = models.TextField(
        blank=True,
        verbose_name="説明",
    )

    data = models.JSONField(
        default=dict,
        blank=True,
        verbose_name="入力データ",
    )

    is_favorite = models.BooleanField(
        default=False,
        verbose_name="お気に入り",
    )

    tags = models.ManyToManyField(
        "Tag",
        blank=True,
        related_name="entries",
        verbose_name="タグ",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        ordering = ["-updated_at"]
        verbose_name = "エントリー"
        verbose_name_plural = "エントリー"

    def __str__(self):
        return self.title

class ImageAsset(models.Model):

    entry = models.ForeignKey(
        Entry,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="images",
        verbose_name="関連エントリー",
    )

    tags = models.ManyToManyField(
        "Tag",
        blank=True,
        related_name="images",
        verbose_name="タグ",
    )

    collection = models.ForeignKey(
        Collection,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="images",
        verbose_name="カテゴリー",
    )

    file = models.FileField(
        storage=PrivateArchiveStorage(),
        upload_to="originals/",
        verbose_name="元画像",
    )

    thumbnail = models.FileField(
        storage=PrivateArchiveStorage(),
        upload_to="thumbnails/",
        blank=True,
        verbose_name="サムネイル",
    )

    original_filename = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="元のファイル名",
    )

    mime_type = models.CharField(
        max_length=100,
        blank=True,
        verbose_name="ファイル形式",
    )

    file_size = models.PositiveBigIntegerField(
        default=0,
        verbose_name="ファイルサイズ",
    )

    caption = models.TextField(
        blank=True,
        verbose_name="画像の説明",
    )

    sort_order = models.PositiveIntegerField(
        default=0,
        verbose_name="表示順",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["sort_order", "id"]
        verbose_name = "画像"
        verbose_name_plural = "画像"

    def __str__(self):
        return self.original_filename or f"Image {self.pk}"

class Tag(models.Model):

    name = models.CharField(
        max_length=100,
        unique=True,
        verbose_name="タグ名",
    )

    slug = models.SlugField(
        max_length=120,
        unique=True,
        verbose_name="識別名",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["name"]
        verbose_name = "タグ"
        verbose_name_plural = "タグ"

    def __str__(self):
        return self.name

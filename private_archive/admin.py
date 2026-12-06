from django.contrib import admin

from .models import (
    Collection,
    FieldDefinition,
    Entry,
    ImageAsset,
    Tag,
)


@admin.register(Collection)
class CollectionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "slug",
        "sort_order",
        "is_active",
        "updated_at",
    )
    list_editable = ("sort_order", "is_active")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("sort_order", "name")


@admin.register(FieldDefinition)
class FieldDefinitionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "collection",
        "field_type",
        "is_required",
        "sort_order",
        "is_active",
    )
    list_filter = ("collection", "field_type", "is_active")
    search_fields = ("name", "key", "collection__name")
    list_editable = ("sort_order", "is_active")
    ordering = ("collection", "sort_order", "id")


@admin.register(Entry)
class EntryAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "collection",
        "is_favorite",
        "created_at",
        "updated_at",
    )
    list_filter = ("collection", "is_favorite")
    search_fields = ("title", "description")
    filter_horizontal = ("tags",)
    ordering = ("-updated_at",)


@admin.register(ImageAsset)
class ImageAssetAdmin(admin.ModelAdmin):
    list_display = (
        "original_filename",
        "collection",
        "entry",
        "mime_type",
        "file_size",
        "created_at",
    )
    list_filter = ("collection", "mime_type")
    search_fields = ("original_filename", "caption")
    filter_horizontal = ("tags",)
    ordering = ("sort_order", "id")


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "created_at")
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("name",)
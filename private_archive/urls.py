from django.urls import path
from .views.auth import ArchiveLoginView, archive_logout
from .views.images import image_serve, image_thumbnail
from .views.dashboard import dashboard
from .views.collections import (
    collection_list,
    collection_create,
    collection_update,
    collection_delete,
    collection_detail,
)
from .views.fields import (
    field_list,
    field_create,
    field_update,
    field_delete,
)
from .views.entries import (
    entry_list,
    entry_create,
    entry_detail,
    entry_update,
    entry_delete,
    image_upload,
    image_delete,
)
from .views.images import image_serve

app_name = "private_archive"

urlpatterns = [
    path("login/", ArchiveLoginView.as_view(), name="login"),
    path("logout/", archive_logout, name="logout"),
    path("", dashboard, name="dashboard"),

    # Collections
    path("collections/", collection_list, name="collection_list"),
    path("collections/new/", collection_create, name="collection_create"),
    path("collections/<int:pk>/edit/", collection_update, name="collection_update"),
    path("collections/<int:pk>/delete/", collection_delete, name="collection_delete"),
    path("collections/<int:pk>/", collection_detail, name="collection_detail"),

    # Fields
    path(
        "collections/<int:collection_pk>/fields/",
        field_list,
        name="field_list",
    ),
    path(
        "collections/<int:collection_pk>/fields/new/",
        field_create,
        name="field_create",
    ),
    path(
        "collections/<int:collection_pk>/fields/<int:pk>/edit/",
        field_update,
        name="field_update",
    ),
    path(
        "collections/<int:collection_pk>/fields/<int:pk>/delete/",
        field_delete,
        name="field_delete",
    ),

    # Entries
    path(
        "collections/<int:collection_pk>/entries/",
        entry_list,
        name="entry_list",
    ),
    path(
        "collections/<int:collection_pk>/entries/new/",
        entry_create,
        name="entry_create",
    ),
        path(
        "collections/<int:collection_pk>/entries/<int:pk>/",
        entry_detail,
        name="entry_detail",
    ),
    path(
        "collections/<int:collection_pk>/entries/<int:pk>/edit/",
        entry_update,
        name="entry_update",
    ),
    path(
        "collections/<int:collection_pk>/entries/<int:pk>/delete/",
        entry_delete,
        name="entry_delete",
    ),
    path(
        "collections/<int:collection_pk>/entries/<int:pk>/images/upload/",
        image_upload,
        name="image_upload",
    ),
    path(
        "collections/<int:collection_pk>/entries/<int:pk>/images/<int:image_pk>/delete/",
        image_delete,
        name="image_delete",
    ),
           # Private Images
    path(
        "images/<int:image_pk>/",
        image_serve,
        name="image_serve",
    ),
    path(
        "images/<int:image_pk>/thumbnail/",
        image_thumbnail,
        name="image_thumbnail",
    ),
]

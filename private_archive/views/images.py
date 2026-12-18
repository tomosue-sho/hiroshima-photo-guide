
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404

from ..models import ImageAsset


def _serve_image_file(field_file, content_type):
    if not field_file:
        raise Http404("Image not found.")

    try:
        image_file = field_file.open("rb")
    except (FileNotFoundError, OSError):
        raise Http404("Image file not found.")

    response = FileResponse(
        image_file,
        content_type=content_type or "application/octet-stream",
    )

    response["Cache-Control"] = "private, no-store"
    response["X-Content-Type-Options"] = "nosniff"

    return response


@login_required
def image_serve(request, image_pk):
    image = get_object_or_404(
        ImageAsset,
        pk=image_pk,
    )

    return _serve_image_file(
        image.file,
        image.mime_type,
    )


@login_required
def image_thumbnail(request, image_pk):
    image = get_object_or_404(
        ImageAsset,
        pk=image_pk,
    )

    return _serve_image_file(
        image.thumbnail,
        "image/webp",
    )

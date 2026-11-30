
from django.shortcuts import render, get_object_or_404

from ..models import Location, Photo


def location_photos(request, location_id):
    location = get_object_or_404(
        Location.objects.select_related("area"),
        id=location_id,
    )

    photos = location.photos.all().order_by("id")

    return render(
        request,
        "places/location_photos.html",
        {
            "location": location,
            "photos": photos,
        }
    )


def photo_exhibition(request):
    photos = (
        Photo.objects
        .filter(
            is_featured=True,
            processing_status="completed",
            location__area__collection="hiroshima",
        )
        .select_related(
            "location",
            "location__area",
        )
        .order_by("exhibition_order", "-id")
    )

    return render(
        request,
        "places/photo_exhibition.html",
        {
            "photos": photos,
        }
    )

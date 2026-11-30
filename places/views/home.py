
from django.shortcuts import render

from ..forms import MessageForm
from ..models import (
    About,
    Area,
    CarpNews,
    Collaborator,
    Gear,
    Location,
    Tag,
)


def home(request):
    locations = (
        Location.objects
        .filter(area__collection="hiroshima")
        .select_related("area")
    )

    areas = (
        Area.objects
        .filter(collection="hiroshima")
        .order_by("name")
    )

    latest_locations = (
        Location.objects
        .filter(
            area__collection="hiroshima",
            added_at__isnull=False,
        )
        .select_related("area")
        .order_by("-added_at", "-id")[:3]
    )

    latest_carp_news = (
        CarpNews.objects
        .filter(
            is_published=True,
        )
        .order_by("-published_at")[:3]
    )

    return render(
        request,
        "places/home.html",
        {
            "locations": locations,
            "areas": areas,
            "latest_locations": latest_locations,
            "latest_carp_news": latest_carp_news,
        }
    )


def about(request):
    about = About.objects.first()

    collaborators = Collaborator.objects.filter(
        is_visible=True
    )

    return render(
        request,
        "places/about.html",
        {
            "about": about,
            "collaborators": collaborators,
        }
    )


def gear_list(request):
    gears = Gear.objects.all()

    return render(
        request,
        "places/gear.html",
        {
            "gears": gears,
        }
    )


def contact(request):
    if request.method == "POST":
        form = MessageForm(request.POST)

        if form.is_valid():
            form.save()
            return render(
                request,
                "places/contact_success.html",
            )
    else:
        form = MessageForm()

    return render(
        request,
        "places/contact.html",
        {
            "form": form,
        }
    )


def tag_list(request):
    tags = Tag.objects.all()

    return render(
        request,
        "places/tag_list.html",
        {
            "tags": tags,
        }
    )


from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from ..models import Collection, Entry, ImageAsset


@login_required
def dashboard(request):
    context = {
        "collection_count": Collection.objects.filter(is_active=True).count(),
        "entry_count": Entry.objects.count(),
        "image_count": ImageAsset.objects.count(),
    }

    return render(
        request,
        "private_archive/dashboard.html",
        context,
    )

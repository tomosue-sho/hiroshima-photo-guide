
from django.shortcuts import render, get_object_or_404

from ..models import DiaryPost


def diary_list(request):

    posts = (
        DiaryPost.objects
        .filter(is_published=True)
        .order_by("-published_at")
    )

    return render(
        request,
        "places/diary_list.html",
        {
            "posts": posts,
        }
    )


def diary_detail(request, slug):
    post = get_object_or_404(
        DiaryPost,
        slug=slug,
        is_published=True,
    )

    return render(
        request,
        "places/diary_detail.html",
        {
            "post": post,
        }
    )

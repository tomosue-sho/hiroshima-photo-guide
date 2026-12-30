
import re

from django.core.paginator import Paginator
from django.shortcuts import render, get_object_or_404

from ..models import WrestlingNews


def wrestling_news_list(request):
    news_list = (
        WrestlingNews.objects
        .filter(is_published=True)
        .prefetch_related("images")
        .order_by("-published_at")
    )

    paginator = Paginator(news_list, 12)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "places/wrestling_news_list.html",
        {
            "news_list": page_obj,
            "page_obj": page_obj,
        },
    )


def wrestling_news_detail(request, slug):
    news = get_object_or_404(
        WrestlingNews,
        slug=slug,
        is_published=True,
    )

    images = list(news.images.all())
    image_by_key = {image.image_key: image for image in images}

    # 本文中の [[image:photo1]] などを画像表示用の要素に分割する
    parts = re.split(
        r"(\[\[image:[A-Za-z0-9_-]+\]\])",
        news.body,
    )

    body_segments = []

    for part in parts:
        match = re.fullmatch(
            r"\[\[image:([A-Za-z0-9_-]+)\]\]",
            part,
        )

        if match:
            image = image_by_key.get(match.group(1))

            if image:
                body_segments.append({"image": image})
            else:
                body_segments.append({"text": part})

        elif part:
            body_segments.append({"text": part})

    return render(
        request,
        "places/wrestling_news_detail.html",
        {
            "news": news,
            "images": images,
            "body_segments": body_segments,
        },
    )

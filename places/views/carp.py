
from django.shortcuts import render, get_object_or_404
from django.core.paginator import Paginator

from ..models import CarpNews, CarpPageSettings


def carp_today(request):

    news_list = (
        CarpNews.objects
        .filter(is_published=True)
        .order_by(
            "-published_at",
            "-id",
        )
    )

    # 1ページあたり20記事
    paginator = Paginator(news_list, 20)

    page_obj = paginator.get_page(
        request.GET.get("page")
    )

    page_settings = (
        CarpPageSettings.objects
        .first()
    )

    return render(
        request,
        "places/carp_today.html",
        {
            "news_list": page_obj.object_list,
            "page_obj": page_obj,
            "page_settings": page_settings,
        },
    )


def carp_news_detail(
    request,
    slug,
):

    news = get_object_or_404(
        CarpNews,
        slug=slug,
        is_published=True,
    )

    return render(
        request,
        "places/carp_detail.html",
        {
            "news": news,
        },
    )


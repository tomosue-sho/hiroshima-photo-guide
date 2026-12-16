import traceback
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q

from ..models import Collection, ImageAsset
from ..forms import CollectionForm


@login_required
def collection_list(request):
    collections = Collection.objects.filter(
        is_active=True
    ).prefetch_related(
        "entries",
        "images",
    )

    for collection in collections:
        collection.cover_image = collection.images.order_by(
            "sort_order",
            "created_at",
            "id",
        ).first()

    return render(
        request,
        "private_archive/collection_list.html",
        {
            "collections": collections,
        },
    )

@login_required
def collection_create(request):
    if request.method == "POST":
        form = CollectionForm(request.POST)

        if form.is_valid():
            form.save()
            return redirect("private_archive:collection_list")

    else:
        form = CollectionForm()

    return render(
        request,
        "private_archive/collection_form.html",
        {
            "form": form,
            "page_heading": "New Collection",
        },
    )


@login_required
def collection_update(request, pk):
    collection = get_object_or_404(Collection, pk=pk)

    if request.method == "POST":
        form = CollectionForm(request.POST, instance=collection)

        if form.is_valid():
            form.save()
            return redirect("private_archive:collection_list")

    else:
        form = CollectionForm(instance=collection)

    return render(
        request,
        "private_archive/collection_form.html",
        {
            "form": form,
            "page_heading": "Edit Collection",
        },
    )


@login_required
def collection_delete(request, pk):
    collection = get_object_or_404(Collection, pk=pk)

    if request.method == "POST":
        images = ImageAsset.objects.filter(
            Q(collection=collection) |
            Q(entry__collection=collection)
        ).distinct()

        try:
            # Delete the actual files from private R2 storage first.
            for image in images:
                if image.file:
                    image.file.delete(save=False)

                if image.thumbnail:
                    image.thumbnail.delete(save=False)

            # Delete image records, then the collection and its entries.
            image_ids = list(images.values_list("id", flat=True))
            ImageAsset.objects.filter(id__in=image_ids).delete()

            collection.delete()

            return redirect("private_archive:collection_list")

        except Exception:
           
            traceback.print_exc()

            return render(
                request,
                "private_archive/collection_confirm_delete.html",
                {
                    "collection": collection,
                    "error": (
                        "画像ファイルの削除に失敗しました。"
                        "コレクションは削除されていません。"
                        "もう一度お試しください。"
                    ),
                },
            )

    return render(
        request,
        "private_archive/collection_confirm_delete.html",
        {
            "collection": collection,
        },
    )



@login_required
def collection_detail(request, pk):
    collection = get_object_or_404(
        Collection.objects.prefetch_related(
            "entries__images",
            "images",
        ),
        pk=pk,
        is_active=True,
    )

    entries = collection.entries.all()

    # 記事ごとに画像を取得
    for entry in entries:
        entry.display_images = entry.images.all()

    return render(
        request,
        "private_archive/collection_detail.html",
        {
            "collection": collection,
            "entries": entries,
            "images": collection.images.all(),
        },
    )

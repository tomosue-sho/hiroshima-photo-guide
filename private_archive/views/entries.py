
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect
from django.core.exceptions import ValidationError

from ..image_processing import prepare_image_files
from ..models import Collection, Entry, ImageAsset
from ..forms import EntryForm, ImageUploadForm


@login_required
def entry_list(request, collection_pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    entries = collection.entries.all().order_by(
        "-updated_at",
        "-created_at",
    )

    return render(
        request,
        "private_archive/entry_list.html",
        {
            "collection": collection,
            "entries": entries,
        },
    )


@login_required
def entry_create(request, collection_pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    field_definitions = collection.fields.filter(
        is_active=True,
    )

    if request.method == "POST":
        form = EntryForm(
            request.POST,
            field_definitions=field_definitions,
        )

        if form.is_valid():
            data = {
                field.key: form.cleaned_data[field.key]
                for field in field_definitions
                if field.key in form.cleaned_data
            }

            Entry.objects.create(
                collection=collection,
                title=form.cleaned_data["title"],
                description=form.cleaned_data["description"],
                data=data,
            )

            return redirect(
                "private_archive:entry_list",
                collection_pk=collection.pk,
            )

    else:
        form = EntryForm(
            field_definitions=field_definitions,
        )

    return render(
        request,
        "private_archive/entry_form.html",
        {
            "form": form,
            "collection": collection,
            "page_heading": "New Entry",
        },
    )


@login_required
def entry_detail(request, collection_pk, pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    entry = get_object_or_404(
        Entry,
        pk=pk,
        collection=collection,
    )

    field_definitions = collection.fields.all()

    custom_fields = []

    for field in field_definitions:
        if field.key in entry.data:
            custom_fields.append({
                "name": field.name,
                "value": entry.data[field.key],
                "field_type": field.field_type,
            })

    images = entry.images.all()

    return render(
        request,
        "private_archive/entry_detail.html",
        {
            "collection": collection,
            "entry": entry,
            "custom_fields": custom_fields,
            "images": images,
        },
    )


@login_required
def entry_update(request, collection_pk, pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    entry = get_object_or_404(
        Entry,
        pk=pk,
        collection=collection,
    )

    field_definitions = collection.fields.filter(
        is_active=True,
    )

    if request.method == "POST":
        form = EntryForm(
            request.POST,
            field_definitions=field_definitions,
        )

        if form.is_valid():
            data = {
                field.key: form.cleaned_data[field.key]
                for field in field_definitions
                if field.key in form.cleaned_data
            }

            entry.title = form.cleaned_data["title"]
            entry.description = form.cleaned_data["description"]
            entry.data = data
            entry.save()

            return redirect(
                "private_archive:entry_detail",
                collection_pk=collection.pk,
                pk=entry.pk,
            )

    else:
        initial_data = entry.data or {}

        initial_data["title"] = entry.title
        initial_data["description"] = entry.description

        form = EntryForm(
            field_definitions=field_definitions,
            initial=initial_data,
        )

    return render(
        request,
        "private_archive/entry_form.html",
        {
            "form": form,
            "collection": collection,
            "entry": entry,
            "page_heading": "Edit Entry",
        },
    )


@login_required
def entry_delete(request, collection_pk, pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    entry = get_object_or_404(
        Entry,
        pk=pk,
        collection=collection,
    )

    if request.method == "POST":
        entry.delete()

        return redirect(
            "private_archive:collection_detail",
            pk=collection.pk,
        )

    return render(
        request,
        "private_archive/entry_confirm_delete.html",
        {
            "collection": collection,
            "entry": entry,
        },
    )



@login_required
def image_upload(request, collection_pk, pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    entry = get_object_or_404(
        Entry,
        pk=pk,
        collection=collection,
    )

    if request.method == "POST":
        form = ImageUploadForm(
            request.POST,
            request.FILES,
        )

        if form.is_valid():
            created_images = []

            try:
                for uploaded_file in form.cleaned_data["images"]:

                    prepared = prepare_image_files(uploaded_file)

                    image = ImageAsset(
                        entry=entry,
                        collection=collection,
                        original_filename=uploaded_file.name,
                        mime_type=prepared["mime_type"],
                        file_size=prepared["file"].size,
                    )

                    try:
                        image.file.save(
                            prepared["file_name"],
                            prepared["file"],
                            save=False,
                        )

                        image.thumbnail.save(
                            prepared["thumbnail_name"],
                            prepared["thumbnail"],
                            save=False,
                        )

                        image.save()

                        created_images.append(image)

                    except Exception:
                        if image.file:
                            image.file.delete(save=False)

                        if image.thumbnail:
                            image.thumbnail.delete(save=False)

                        raise

                return redirect(
                    "private_archive:collection_detail",
                    pk=collection.pk,
                )

            except Exception:
                # 今回のアップロードで作成した画像を可能な範囲で削除
                for image in created_images:
                    if image.file:
                        image.file.delete(save=False)

                    if image.thumbnail:
                        image.thumbnail.delete(save=False)

                    image.delete()

                form.add_error(
                    None,
                    "画像の変換または保存に失敗しました。"
                    "画像形式やファイルサイズを確認して、もう一度お試しください。",
                )

    else:
        form = ImageUploadForm()

    return render(
        request,
        "private_archive/image_upload.html",
        {
            "form": form,
            "collection": collection,
            "entry": entry,
        },
    )


@login_required
def image_delete(request, collection_pk, pk, image_pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    entry = get_object_or_404(
        Entry,
        pk=pk,
        collection=collection,
    )

    image = get_object_or_404(
        ImageAsset,
        pk=image_pk,
        entry=entry,
    )

    if request.method == "POST":
        if image.file:
            image.file.delete(save=False)

        if image.thumbnail:
            image.thumbnail.delete(save=False)

        image.delete()

        return redirect(
            "private_archive:collection_detail",
            pk=collection.pk,
        )

    return render(
        request,
        "private_archive/image_confirm_delete.html",
        {
            "collection": collection,
            "entry": entry,
            "image": image,
        },
    )

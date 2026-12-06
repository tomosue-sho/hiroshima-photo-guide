from django.contrib.auth.decorators import login_required
from django.shortcuts import render, get_object_or_404, redirect

from ..models import Collection, FieldDefinition
from ..forms import FieldDefinitionForm


@login_required
def field_list(request, collection_pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    fields = collection.fields.all()

    return render(
        request,
        "private_archive/field_list.html",
        {
            "collection": collection,
            "fields": fields,
        },
    )


@login_required
def field_create(request, collection_pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    if request.method == "POST":
        form = FieldDefinitionForm(request.POST)

        if form.is_valid():
            field = form.save(commit=False)
            field.collection = collection
            field.save()

            return redirect(
                "private_archive:field_list",
                collection_pk=collection.pk,
            )

    else:
        form = FieldDefinitionForm()

    return render(
        request,
        "private_archive/field_form.html",
        {
            "form": form,
            "collection": collection,
            "page_heading": "New Field",
        },
    )


@login_required
def field_update(request, collection_pk, pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    field = get_object_or_404(
        FieldDefinition,
        pk=pk,
        collection=collection,
    )

    if request.method == "POST":
        form = FieldDefinitionForm(request.POST, instance=field)

        if form.is_valid():
            form.save()

            return redirect(
                "private_archive:field_list",
                collection_pk=collection.pk,
            )

    else:
        form = FieldDefinitionForm(instance=field)

    return render(
        request,
        "private_archive/field_form.html",
        {
            "form": form,
            "collection": collection,
            "page_heading": "Edit Field",
        },
    )


@login_required
def field_delete(request, collection_pk, pk):
    collection = get_object_or_404(
        Collection,
        pk=collection_pk,
        is_active=True,
    )

    field = get_object_or_404(
        FieldDefinition,
        pk=pk,
        collection=collection,
    )

    if request.method == "POST":
        field.delete()

        return redirect(
            "private_archive:field_list",
            collection_pk=collection.pk,
        )

    return render(
        request,
        "private_archive/field_confirm_delete.html",
        {
            "collection": collection,
            "field": field,
        },
    )
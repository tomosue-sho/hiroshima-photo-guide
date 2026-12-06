from django import forms
from PIL import Image
from .models import Collection, FieldDefinition


class CollectionForm(forms.ModelForm):
    class Meta:
        model = Collection
        fields = [
            "name",
            "slug",
            "description",
            "icon",
            "sort_order",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "カテゴリー名",
            }),
            "slug": forms.TextInput(attrs={
                "placeholder": "category-name",
            }),
            "description": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "カテゴリーの説明",
            }),
            "icon": forms.TextInput(attrs={
                "placeholder": "例：📷",
            }),
            "sort_order": forms.NumberInput(attrs={
                "min": 0,
            }),
        }


class FieldDefinitionForm(forms.ModelForm):

    class Meta:
        model = FieldDefinition

        fields = [
            "name",
            "key",
            "field_type",
            "options",
            "is_required",
            "sort_order",
            "is_active",
        ]

        widgets = {
            "name": forms.TextInput(attrs={
                "placeholder": "例：メーカー",
            }),
            "key": forms.TextInput(attrs={
                "placeholder": "例：manufacturer",
            }),
            "options": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": '例：["Canon", "Nikon", "SIGMA"]',
            }),
            "sort_order": forms.NumberInput(attrs={
                "min": 0,
            }),
        }

class EntryForm(forms.Form):

    title = forms.CharField(
        max_length=200,
        label="タイトル",
        required=True,
        widget=forms.TextInput(attrs={
            "placeholder": "エントリーのタイトル",
        }),
    )

    description = forms.CharField(
        label="説明",
        required=False,
        widget=forms.Textarea(attrs={
            "rows": 4,
            "placeholder": "説明やメモ",
        }),
    )

    def __init__(
        self,
        *args,
        field_definitions,
        initial_data=None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        initial_data = initial_data or {}

        for definition in field_definitions:

            if not definition.is_active:
                continue

            key = definition.key
            label = definition.name
            required = definition.is_required
            field_type = definition.field_type
            options = definition.options or []

            if field_type == "text":
                field = forms.CharField(
                    label=label,
                    required=required,
                )

            elif field_type == "textarea":
                field = forms.CharField(
                    label=label,
                    required=required,
                    widget=forms.Textarea(attrs={
                        "rows": 4,
                    }),
                )

            elif field_type == "number":
                field = forms.FloatField(
                    label=label,
                    required=required,
                )

            elif field_type == "date":
                field = forms.DateField(
                    label=label,
                    required=required,
                    widget=forms.DateInput(attrs={
                        "type": "date",
                    }),
                )

            elif field_type == "url":
                field = forms.URLField(
                    label=label,
                    required=required,
                )

            elif field_type == "select":
                choices = [
                    (str(option), str(option))
                    for option in options
                ]

                field = forms.ChoiceField(
                    label=label,
                    required=required,
                    choices=[("", "選択してください")] + choices,
                )

            elif field_type == "multiselect":
                choices = [
                    (str(option), str(option))
                    for option in options
                ]

                field = forms.MultipleChoiceField(
                    label=label,
                    required=required,
                    choices=choices,
                    widget=forms.CheckboxSelectMultiple,
                )

            elif field_type == "checkbox":
                field = forms.BooleanField(
                    label=label,
                    required=required,
                )

            elif field_type == "rating":
                field = forms.IntegerField(
                    label=label,
                    required=required,
                    min_value=1,
                    max_value=5,
                    widget=forms.NumberInput(attrs={
                        "min": 1,
                        "max": 5,
                    }),
                )

            else:
                continue

            if key in initial_data:
                field.initial = initial_data[key]

            self.fields[key] = field

class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.FileField):
    widget = MultipleFileInput

    MAX_FILE_SIZE = 20 * 1024 * 1024

    def clean(self, data, initial=None):
        if not data:
            return []

        if isinstance(data, (list, tuple)):
            files = data
        else:
            files = [data]

        cleaned_files = []

        for uploaded_file in files:
            cleaned_file = super().clean(uploaded_file, initial)

            if cleaned_file.size > self.MAX_FILE_SIZE:
                raise forms.ValidationError(
                    "画像1枚あたりの容量は20MB以下にしてください。"
                )

            try:
                image = Image.open(cleaned_file)
                image.verify()

                if image.format not in ["JPEG", "PNG", "WEBP"]:
                    raise forms.ValidationError(
                        "JPEG、PNG、WebP形式の画像のみアップロードできます。"
                    )

            except forms.ValidationError:
                raise

            except Exception:
                raise forms.ValidationError(
                    "有効な画像ファイルではありません。"
                )

            cleaned_file.seek(0)
            cleaned_files.append(cleaned_file)

        return cleaned_files

class ImageUploadForm(forms.Form):

    images = MultipleImageField(
        label="画像を選択",
        required=True,
    )

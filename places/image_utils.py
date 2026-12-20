
from io import BytesIO
from pathlib import Path

import exifread
from django.core.files import File
from PIL import Image, ImageOps
from django.db.models import Model

# WebP設定：従来の値を維持
VARIANT_SETTINGS = {
    "large": (1800, 82),
    "medium": (1200, 78),
    "thumb": (600, 75),
}

PHOTO_IMAGE_FIELDS = {
    "large": "image_large",
    "medium": "image_medium",
    "thumb": "image_thumb",
}


def build_variant_filename(original_name: str, suffix: str) -> str:
    """
    元画像名からWebP用のファイル名を作る。
    例: FP000909.JPG -> FP000909_large.webp
    """
    stem = Path(original_name).stem

    safe_stem = "".join(
        c if c.isalnum() or c in ("-", "_") else "_"
        for c in stem
    )

    return f"{safe_stem}_{suffix}.webp"


def extract_exif_from_open_file(image_file):
    """
    開いている画像ファイルからEXIF情報を取得する。
    呼び出し元でファイル位置を先頭に戻すこと。
    """
    tags = exifread.process_file(
        image_file,
        details=False,
    )

    data = {}

    exif_mapping = {
        "lens": "EXIF LensModel",
        "camera": "Image Model",
        "iso": "EXIF ISOSpeedRatings",
        "aperture": "EXIF FNumber",
        "shutter_speed": "EXIF ExposureTime",
        "focal_length": "EXIF FocalLength",
    }

    for field_name, tag_name in exif_mapping.items():
        value = tags.get(tag_name)

        if value:
            data[field_name] = str(value)

    return data

def save_webp_variant(
    image,
    image_field,
    original_name,
    suffix,
    max_width,
    quality,
    already_oriented=False,
):
    """
    PIL Image / Django ImageField の両方に対応。
    WebPを1種類ずつ生成し、直ちにストレージへ保存する。
    """

    is_field_file = (
        hasattr(image, "open")
        and hasattr(image, "storage")
    )

    source = None
    oriented = None
    variant = None

    try:
        if is_field_file:
            image.open("rb")
            source = Image.open(image)
        else:
            source = image

        # 先頭フレームを使用
        source.seek(0)

        if already_oriented:
            oriented = source
        else:
            oriented = ImageOps.exif_transpose(source)

        # 色モードを変換
        if oriented.mode not in ("RGB", "RGBA"):
            variant = oriented.convert("RGB")
        else:
            variant = oriented

        # 指定幅を超える場合のみ縮小
        if variant.width > max_width:
            new_height = round(
                variant.height * max_width / variant.width
            )

            resized = variant.resize(
                (max_width, new_height),
                Image.Resampling.LANCZOS,
            )

            if variant is not oriented:
                variant.close()

            variant = resized

        filename = build_variant_filename(
            original_name,
            suffix,
        )

        with BytesIO() as output:
            variant.save(
                output,
                format="WEBP",
                quality=quality,
                method=4,
            )

            output.seek(0)

            content = File(
                output,
                name=filename,
            )

            image_field.save(
                filename,
                content,
                save=False,
            )

    finally:
        if variant is not None and variant is not oriented:
            variant.close()

        if oriented is not None and oriented is not source:
            oriented.close()

        if is_field_file:
            if source is not None:
                source.close()

            image.close()

def save_image_variants_from_open_image(
    instance,
    image,
    original_name,
    image_fields,
):
    """
    開いている画像からWebPを1種類ずつ生成・保存する。

    image_fields:
        {
            "large": "image_large",
            "medium": "image_medium",
            "thumb": "image_thumb",
        }
    """
    for name, (max_width, quality) in VARIANT_SETTINGS.items():

        field_name = image_fields[name]

        image_field = getattr(
            instance,
            field_name,
        )

        save_webp_variant(
            image=image,
            image_field=image_field,
            original_name=original_name,
            suffix=name,
            max_width=max_width,
            quality=quality,
            already_oriented=True,
        )

        # 1枚保存するたびにDBへ反映
        Model.save(
            instance,
            update_fields=[field_name],
        )

        print(
            f"WEBP SAVED: {instance.__class__.__name__} "
            f"{instance.pk} {name}"
        )


def create_and_save_image_variants(instance):
    """
    Area / Location用。

    元画像からWebPを1種類ずつ生成・保存する。
    """
    if not instance.image:
        raise ValueError("Image file does not exist.")

    original_name = instance.image.name

    instance.image.open("rb")

    try:
        with Image.open(instance.image) as source:
            source.seek(0)

            oriented = ImageOps.exif_transpose(source)

            try:
                if oriented.mode not in ("RGB", "RGBA"):
                    converted = oriented.convert("RGB")

                    if oriented is not source:
                        oriented.close()

                    oriented = converted

                save_image_variants_from_open_image(
                    instance=instance,
                    image=oriented,
                    original_name=original_name,
                    image_fields=PHOTO_IMAGE_FIELDS,
                )

            finally:
                if oriented is not source:
                    oriented.close()

    finally:
        instance.image.close()


def process_photo_image(photo):
    """
    Photoの元画像からWebPとEXIFを生成する。

    Large / Medium / Thumbを1枚ずつ生成・保存する。
    """

    if not photo.image:
        photo.processing_status = "failed"
        photo.processing_error = "Image file does not exist."

        photo.save(
            update_fields=[
                "processing_status",
                "processing_error",
            ]
        )

        return False

    try:
        photo.processing_status = "processing"
        photo.processing_error = None

        photo.save(
            update_fields=[
                "processing_status",
                "processing_error",
            ]
        )

        original_name = photo.image.name
        exif_data = {}

        photo.image.open("rb")

        try:
            # EXIF取得
            try:
                exif_data = extract_exif_from_open_file(
                    photo.image
                )

            except Exception as e:
                print("EXIF SKIPPED:", e)

            photo.image.seek(0)

            with Image.open(photo.image) as source:
                source.seek(0)

                oriented = ImageOps.exif_transpose(source)

                try:
                    if oriented.mode not in ("RGB", "RGBA"):
                        converted = oriented.convert("RGB")

                        if oriented is not source:
                            oriented.close()

                        oriented = converted

                    save_image_variants_from_open_image(
                        instance=photo,
                        image=oriented,
                        original_name=original_name,
                        image_fields=PHOTO_IMAGE_FIELDS,
                    )

                finally:
                    if oriented is not source:
                        oriented.close()

        finally:
            photo.image.close()

        # EXIF情報を既存値が空の場合のみ設定
        update_fields = []

        exif_mapping = {
            "lens": "lens",
            "camera": "camera",
            "iso": "iso",
            "aperture": "aperture",
            "shutter_speed": "shutter_speed",
            "focal_length": "focal_length",
        }

        for exif_key, model_field in exif_mapping.items():

            if (
                not getattr(photo, model_field)
                and exif_data.get(exif_key)
            ):
                setattr(
                    photo,
                    model_field,
                    exif_data[exif_key],
                )

                update_fields.append(model_field)

        photo.processing_status = "completed"
        photo.processing_error = None

        update_fields.extend([
            "processing_status",
            "processing_error",
        ])

        photo.save(
            update_fields=list(dict.fromkeys(update_fields))
        )

        print(
            "PHOTO IMAGE PROCESSING COMPLETED:",
            photo.pk,
        )

        return True

    except Exception as e:

        photo.processing_status = "failed"
        photo.processing_error = str(e)

        photo.save(
            update_fields=[
                "processing_status",
                "processing_error",
            ]
        )

        print(
            "PHOTO IMAGE PROCESSING FAILED:",
            photo.pk,
            e,
        )

        return False

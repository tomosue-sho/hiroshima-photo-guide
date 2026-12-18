
import io
import uuid

from PIL import Image, ImageOps
from django.core.files.base import ContentFile


# 保存用画像
ORIGINAL_MAX_SIZE = (1600, 1600)
ORIGINAL_QUALITY = 82

# サムネイル
THUMBNAIL_MAX_SIZE = (400, 400)
THUMBNAIL_QUALITY = 78


def _convert_to_webp(image, max_size, quality):
    """
    Pillowの画像をWebPに変換してContentFileで返す。
    透過情報とICCプロファイルは可能な範囲で保持する。
    """
    image = ImageOps.exif_transpose(image)
    image.thumbnail(max_size, Image.Resampling.LANCZOS)

    has_alpha = (
        image.mode in ("RGBA", "LA")
        or "transparency" in image.info
    )

    if has_alpha:
        image = image.convert("RGBA")
    else:
        image = image.convert("RGB")

    icc_profile = image.info.get("icc_profile")

    buffer = io.BytesIO()

    save_options = {
        "format": "WEBP",
        "quality": quality,
        "method": 6,
    }

    if icc_profile:
        save_options["icc_profile"] = icc_profile

    image.save(buffer, **save_options)

    return ContentFile(buffer.getvalue())


def prepare_image_files(uploaded_file):
    """
    アップロード画像から保存用画像とサムネイルを生成する。

    通常画像:
        保存用 WebP 1600px
        サムネイル WebP 400px

    アニメーションWebP:
        保存用は元データを維持
        サムネイルは先頭フレームから生成
    """

    uploaded_file.seek(0)

    with Image.open(uploaded_file) as source:
        # アニメーション画像かどうか
        is_animated = (
            getattr(source, "is_animated", False)
            and getattr(source, "n_frames", 1) > 1
        )

        if is_animated:
            # アニメーションは変換せず元データを保持
            uploaded_file.seek(0)
            original_content = ContentFile(uploaded_file.read())

            # サムネイル用に先頭フレームを取得
            source.seek(0)
            thumbnail_source = source.copy()

            thumbnail_content = _convert_to_webp(
                thumbnail_source,
                THUMBNAIL_MAX_SIZE,
                THUMBNAIL_QUALITY,
            )

            filename = uploaded_file.name.rsplit(".", 1)[0]

            return {
                "file": original_content,
                "file_name": uploaded_file.name,
                "thumbnail": thumbnail_content,
                "thumbnail_name": f"{uuid.uuid4().hex}.webp",
                "mime_type": "image/webp",
            }

        # 通常画像はWebPに変換
        image = source.copy()

        original_content = _convert_to_webp(
            image,
            ORIGINAL_MAX_SIZE,
            ORIGINAL_QUALITY,
        )

        # サムネイルも別途生成
        thumbnail_source = source.copy()

        thumbnail_content = _convert_to_webp(
            thumbnail_source,
            THUMBNAIL_MAX_SIZE,
            THUMBNAIL_QUALITY,
        )

    return {
        "file": original_content,
        "file_name": f"{uuid.uuid4().hex}.webp",
        "thumbnail": thumbnail_content,
        "thumbnail_name": f"{uuid.uuid4().hex}.webp",
        "mime_type": "image/webp",
    }


import io
import uuid

from PIL import Image, ImageOps

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db.models import Q

from private_archive.models import ImageAsset


class Command(BaseCommand):
    help = "既存画像のサムネイルを一括生成します"

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit",
            type=int,
            default=None,
            help="処理する画像の最大数",
        )

        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="実際には保存せず、対象件数だけ確認する",
        )

    def handle(self, *args, **options):
        limit = options["limit"]
        dry_run = options["dry_run"]

        queryset = ImageAsset.objects.filter(
            Q(thumbnail__isnull=True) |
            Q(thumbnail="")
        ).order_by("id")

        total = queryset.count()

        if limit:
            queryset = queryset[:limit]
            total = min(total, limit)

        self.stdout.write(
            self.style.SUCCESS(
                f"サムネイル未生成の画像: {total} 枚"
            )
        )

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    "確認モードです。画像の保存は行いません。"
                )
            )
            return

        success = 0
        failed = 0

        for index, image_asset in enumerate(
            queryset.iterator(chunk_size=20),
            start=1,
        ):
            try:
                if not image_asset.file:
                    raise ValueError("元画像がありません")

                # R2から元画像を取得
                with image_asset.file.open("rb") as source_file:
                    with Image.open(source_file) as source:
                        # アニメーション画像は先頭フレームを使用
                        source.seek(0)

                        converted = ImageOps.exif_transpose(
                            source.copy()
                        )

                        converted.thumbnail(
                            (400, 400),
                            Image.Resampling.LANCZOS,
                        )

                        has_alpha = (
                            converted.mode in ("RGBA", "LA")
                            or "transparency" in converted.info
                        )

                        if has_alpha:
                            converted = converted.convert("RGBA")
                        else:
                            converted = converted.convert("RGB")

                        icc_profile = converted.info.get(
                            "icc_profile"
                        )

                        buffer = io.BytesIO()

                        save_options = {
                            "format": "WEBP",
                            "quality": 78,
                            "method": 6,
                        }

                        if icc_profile:
                            save_options["icc_profile"] = icc_profile

                        converted.save(
                            buffer,
                            **save_options,
                        )

                # R2にサムネイルを保存
                filename = f"{uuid.uuid4().hex}.webp"

                image_asset.thumbnail.save(
                    filename,
                    ContentFile(buffer.getvalue()),
                    save=False,
                )

                # DBを更新
                image_asset.save(
                    update_fields=["thumbnail"]
                )

                success += 1

                self.stdout.write(
                    f"[{index}/{total}] 成功: ImageAsset {image_asset.pk}"
                )

            except Exception as error:
                failed += 1

                self.stderr.write(
                    self.style.ERROR(
                        f"[{index}/{total}] 失敗: "
                        f"ImageAsset {image_asset.pk}: {error}"
                    )
                )

        self.stdout.write("")
        self.stdout.write(
            self.style.SUCCESS(
                f"処理完了: 成功 {success} 枚 / 失敗 {failed} 枚"
            )
        )

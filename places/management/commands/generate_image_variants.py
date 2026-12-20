
from django.core.management.base import BaseCommand

from places.models import Area, Location
from places.image_utils import create_and_save_image_variants


class Command(BaseCommand):
    help = "既存のArea/Location画像からWebP縮小版を生成します"

    def handle(self, *args, **options):
        self.generate_for_areas()
        self.generate_for_locations()

    def generate_variants(self, queryset, model_name):
        success_count = 0
        skipped_count = 0
        failed_count = 0

        for instance in queryset.iterator(chunk_size=50):

            if not instance.image:
                continue

            if (
                instance.image_large
                and instance.image_medium
                and instance.image_thumb
            ):
                self.stdout.write(
                    f"{model_name} skip: "
                    f"{instance.id} {instance.name}"
                )
                skipped_count += 1
                continue

            try:
                create_and_save_image_variants(instance)

                self.stdout.write(
                    self.style.SUCCESS(
                        f"{model_name} done: "
                        f"{instance.id} {instance.name}"
                    )
                )

                success_count += 1

            except Exception as e:
                self.stdout.write(
                    self.style.ERROR(
                        f"{model_name} failed: "
                        f"{instance.id} {instance.name} / {e}"
                    )
                )

                failed_count += 1

        self.stdout.write("")
        self.stdout.write(
            f"{model_name} finished. "
            f"Success: {success_count}, "
            f"Skipped: {skipped_count}, "
            f"Failed: {failed_count}"
        )

    def generate_for_areas(self):
        self.stdout.write("Area画像の変換を開始します")

        areas = Area.objects.exclude(image="").order_by("id")

        self.generate_variants(
            areas,
            "Area",
        )

    def generate_for_locations(self):
        self.stdout.write("Location画像の変換を開始します")

        locations = Location.objects.exclude(image="").order_by("id")

        self.generate_variants(
            locations,
            "Location",
        )

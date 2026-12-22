import os
from pathlib import Path

os.environ.setdefault(
    "DJANGO_SETTINGS_MODULE",
    "Planteer.settings"
)

import django

django.setup()

from django.conf import settings
from django.core.files import File
from django.core.files.storage import default_storage
from plants.models import Plant, Country


def sync_media():

    if not settings.USE_BUCKET:
        return

    bucket_name = os.environ["AWS_S3_BUCKET_NAME"]

    marker = settings.DATA_DIR / ".bucket_media_synced"

    if marker.exists() and marker.read_text().strip() == bucket_name:
        print("Media already migrated.")
        return

    names = set(
        Plant.objects.values_list("image", flat=True)
    )

    names.update(
        Country.objects.values_list("flag", flat=True)
    )

    media_root = Path(settings.MEDIA_ROOT).resolve()

    for name in sorted(filter(None, names)):

        if default_storage.exists(name):
            print(f"Already uploaded: {name}")
            continue

        source = (media_root / name).resolve()

        if not source.is_relative_to(media_root):
            raise ValueError("Invalid media path")

        if not source.is_file():
            raise FileNotFoundError(name)

        with source.open("rb") as file:
            saved_name = default_storage.save(
                name,
                File(file)
            )

        if saved_name != name:
            raise RuntimeError("Unexpected uploaded filename")

        print(f"Uploaded: {name}")

    marker.write_text(bucket_name)

    print("Cloud media migration completed.")


if __name__ == "__main__":
    sync_media()
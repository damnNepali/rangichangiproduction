from pathlib import Path

from django.core.files import File
from django.core.management.base import BaseCommand, CommandError

from studio.models import EVENT_TYPES, GalleryImage

EXTS = {".jpg", ".jpeg", ".png", ".webp"}


class Command(BaseCommand):
    help = ("Add every photo in a folder to the website gallery. "
            "Example: python manage.py import_photos ~/Pictures/weddings --type wedding --featured")

    def add_arguments(self, parser):
        parser.add_argument("folder")
        parser.add_argument("--type", default="wedding", choices=[k for k, _ in EVENT_TYPES])
        parser.add_argument("--featured", action="store_true", help="Also show them in Featured stories")

    def handle(self, folder, type, featured, **options):
        root = Path(folder).expanduser()
        if not root.is_dir():
            raise CommandError(f"Folder not found: {root}")
        files = sorted(p for p in root.iterdir() if p.suffix.lower() in EXTS)
        for path in files:
            with path.open("rb") as fh:
                GalleryImage.objects.create(category=type, featured=featured, image=File(fh, name=path.name))
        self.stdout.write(self.style.SUCCESS(f"Added {len(files)} photos as {type}."))

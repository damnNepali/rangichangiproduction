from django.core.management.base import BaseCommand

from studio.models import Package

from .seed import PACKAGES


class Command(BaseCommand):
    help = ("Put the current event packages on the website. Old event packages are hidden "
            "(not deleted), so you can switch them back on in Studio → Packages.")

    def handle(self, *args, **options):
        new = [row for row in PACKAGES if row[0] == "event"]
        names = {row[1] for row in new}
        hidden = Package.objects.filter(category="event").exclude(name__in=names).update(is_active=False)
        for i, (cat, name, tag, price, unit, inc) in enumerate(new):
            Package.objects.update_or_create(
                category=cat, name=name,
                defaults={"tagline": tag, "price": price, "unit": unit, "includes": inc, "order": i, "is_active": True})
        self.stdout.write(f"{len(new)} event packages are on the website. {hidden} old ones hidden.")

"""Put the December 2026 event packages on the website, once.

Old event packages are hidden (not deleted), so they can be switched back on in Studio → Packages.
A brand-new database is left alone: `manage.py seed` adds the packages there.
"""
from django.db import migrations

PACKAGES = [
    ("Wedding", "The wedding day", 40000, "1 day",
     "2 cameramen (photo and video)\n1 high-quality Karizma album\nAll photos and videos in Google Drive"),
    ("Reception", "Stage, guests and the party", 25000, "1 day",
     "2 cameramen (photo and video)\nAll photos and videos in Google Drive"),
    ("Haldi & Mehendi", "Colour, music and close family", 25000, "1 day",
     "2 cameramen (photo and video)\nDrone shots included\nAll photos and videos in Google Drive"),
    ("Pasni", "Baby's first rice ceremony", 25000, "1 day",
     "2 cameramen (photo and video)\nKarizma album included\nAll photos and videos in Google Drive"),
    ("Full Wedding: One Side", "Haldi & mehendi, wedding and reception", 90000, "3 days",
     "Haldi & mehendi, wedding and reception\n2 cameramen on every day\nAll photos and videos in Google Drive"),
    ("Full Wedding: Both Sides", "Bride's and groom's families, all 3 days", 130000, "3 days",
     "Haldi & mehendi, wedding and reception\n4 cameramen, 2 for each side\n2 Karizma albums\nAll photos and videos in Google Drive"),
]


def forwards(apps, schema_editor):
    Package = apps.get_model("studio", "Package")
    if not Package.objects.exists():
        return
    names = [p[0] for p in PACKAGES]
    Package.objects.filter(category="event").exclude(name__in=names).update(is_active=False)
    for i, (name, tag, price, unit, inc) in enumerate(PACKAGES):
        Package.objects.update_or_create(
            category="event", name=name,
            defaults={"tagline": tag, "price": price, "unit": unit, "includes": inc, "order": i, "is_active": True})


class Migration(migrations.Migration):
    dependencies = [("studio", "0005_gallery_videos")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]

import datetime

from django.core.management.base import BaseCommand
from django.utils import timezone

from studio.models import Booking, Invitation, InvitationEvent, Invoice, InvoiceItem, Package

PACKAGES = [
    ("event", "Wedding", "The wedding day", 40000, "1 day",
     "2 cameramen (photo and video)\n1 high-quality Karizma album\nAll photos and videos in Google Drive"),
    ("event", "Reception", "Stage, guests and the party", 25000, "1 day",
     "2 cameramen (photo and video)\nAll photos and videos in Google Drive"),
    ("event", "Haldi & Mehendi", "Colour, music and close family", 25000, "1 day",
     "2 cameramen (photo and video)\nDrone shots included\nAll photos and videos in Google Drive"),
    ("event", "Pasni", "Baby's first rice ceremony", 25000, "1 day",
     "2 cameramen (photo and video)\nKarizma album included\nAll photos and videos in Google Drive"),
    ("event", "Full Wedding: One Side", "Haldi & mehendi, wedding and reception", 90000, "3 days",
     "Haldi & mehendi, wedding and reception\n2 cameramen on every day\nAll photos and videos in Google Drive"),
    ("event", "Full Wedding: Both Sides", "Bride's and groom's families, all 3 days", 130000, "3 days",
     "Haldi & mehendi, wedding and reception\n4 cameramen, 2 for each side\n2 Karizma albums\nAll photos and videos in Google Drive"),
    ("business", "Product Shoot", "Catalogue and ad-ready photos", 15000, "per session",
     "Up to 20 products\nStudio lighting and styling\n5 edited photos per product\nSized for web and Instagram"),
    ("business", "Reels Monthly", "A steady feed without the effort", 30000, "per month",
     "8 business reels\n1 shoot day each month\nCaptions and cover designs\nMonthly bill and report"),
    ("business", "Full Social", "We run the page for you", 55000, "per month",
     "12 reels and 12 posts\nPosting, replies and inbox\nBoosted ads set up and tracked\nProduct photos refreshed monthly"),
]


class Command(BaseCommand):
    help = "Create starter packages. Add --demo for sample bookings and one sample bill."

    def add_arguments(self, parser):
        parser.add_argument("--demo", action="store_true")

    def handle(self, *args, demo=False, **options):
        if not Package.objects.exists():
            for i, (cat, name, tag, price, unit, inc) in enumerate(PACKAGES):
                Package.objects.create(category=cat, name=name, tagline=tag, price=price, unit=unit, includes=inc, order=i)
            self.stdout.write("Starter packages created. Change names and prices in Studio → Packages.")
        if demo and not Booking.objects.exists():
            today, t = timezone.localdate(), datetime.time
            wedding = Package.objects.filter(name="Wedding").first()
            rows = [
                ("Sample: Aarav & Sita", "9800000001", "Wedding of Aarav and Sita", "wedding", 3, "Hotel in Lazimpat", wedding, 85000, 30000, "confirmed"),
                ("Sample: Karki family", "9800000002", "Bratabandha of Ayush", "bratabandha", 9, "Pashupati area", None, 28000, 10000, "confirmed"),
                ("Sample: Maya Gurung", "9800000003", "Pasni of baby Aarohi", "pasni", 10, "Baneshwor", None, 25000, 25000, "confirmed"),
                ("Sample: Rohan Thapa", "9800000004", "Reception · Rohan Thapa", "reception", 16, "Bhaktapur", None, 0, 0, "enquiry"),
            ]
            for name, phone, event, kind, days, place, pack, total, adv, status in rows:
                Booking.objects.create(client_name=name, phone=phone, event_name=event, event_type=kind,
                                       event_date=today + datetime.timedelta(days=days), start_time=t(10, 0), end_time=t(18, 0),
                                       location=place, package=pack, total_cost=total, advance=adv, status=status)
            inv = Invoice.objects.create(client_name="Sample client", business_name="Sample Cafe, Putalisadak",
                                         phone="9800000005", address="Putalisadak, Kathmandu",
                                         period_start=today.replace(day=1), period_end=today, paid=20000)
            InvoiceItem.objects.create(invoice=inv, description="Social media management (monthly)", quantity=1, rate=30000)
            InvoiceItem.objects.create(invoice=inv, description="Business reels", quantity=4, rate=3500)
            InvoiceItem.objects.create(invoice=inv, description="Facebook and Instagram ad budget", quantity=1, rate=10000)
            self.stdout.write("Sample bookings and one sample bill created. Delete them before going live.")

        if demo and not Invitation.objects.exists():
            today, t = timezone.localdate(), datetime.time
            inv = Invitation.objects.create(
                groom_name="Aarav", bride_name="Sita", groom_name_np="आरव", bride_name_np="सीता",
                groom_parents="Son of Mr. Hari Prasad Sharma & Mrs. Gita Sharma",
                bride_parents="Daughter of Mr. Ram Bahadur Thapa & Mrs. Laxmi Thapa", family_phone="9800000001")
            for kind, days, hour, venue in [("engagement", 20, 16, "Hotel Annapurna, Durbar Marg"),
                                            ("mehendi", 33, 14, "Sharma Niwas, Baneshwor"),
                                            ("wedding", 35, 11, "Pashupati Bibaha Mandap"),
                                            ("reception", 36, 18, "Hotel Yak & Yeti, Durbar Marg")]:
                InvitationEvent.objects.create(invitation=inv, kind=kind, date=today + datetime.timedelta(days=days),
                                               time=t(hour, 0), venue=venue, address="Kathmandu")
            self.stdout.write(f"Sample invitation created at /{inv.slug}/")

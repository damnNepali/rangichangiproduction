import datetime
from collections import Counter

from django.conf import settings
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import bs as B
from . import cal
from .forms import EnquiryForm
from .models import Booking, GalleryImage, Package, SiteAsset

EVENT_ROWS = [
    ("wedding", "Wedding", "Full-day photo and cinematic film, from janti to bidai."),
    ("engagement", "Engagement", "The ring, the families and the portraits in between."),
    ("reception", "Reception", "Stage, guests and a highlight reel ready to share."),
    ("haldi", "Haldi & Mehendi", "Close, colourful and candid, the way these days feel."),
    ("bratabandha", "Bratabandha", "Every ritual covered in order, with family portraits."),
    ("pasni", "Pasni", "The first rice, the first outfit, and patient hands with babies."),
    ("live", "Live coverage", "Multi-camera streaming for concerts, seminars and launches."),
    ("drone", "Drone shoot", "Venue fly-overs and aerial entries for any event."),
]
BUSINESS_TILES = [
    ("product", "Product photoshoot", "Clean catalogue shots and styled scenes."),
    ("ad", "Business ads", "Scripted, shot and cut for TV and social."),
    ("ad", "Business reels", "Short vertical videos made to be watched twice."),
    ("social", "Social media management", "Monthly content, posting and replies handled."),
    ("social", "Run ads", "Facebook, Instagram and TikTok campaigns with reports."),
    ("website", "Websites", "Fast sites for shops, venues and brands."),
    ("documentary", "Documentary", "Stories of people, places and organisations."),
    ("live", "Drone & live", "Aerials for property and tourism, plus live streams."),
]


def _booked_dates(start, end):
    counts = Counter(Booking.objects.filter(
        event_date__range=(start, end), status__in=["confirmed", "completed"],
    ).values_list("event_date", flat=True))
    return {d for d, n in counts.items() if n >= settings.MAX_EVENTS_PER_DAY}


def _calendar(request):
    from . import bs as B
    today = timezone.localdate()
    year, month = cal.read_month(request, today)
    now = B.to_bs(today)
    if (year, month) < (now.year, now.month):
        year, month = now.year, now.month
    ctx = cal.month_context(year, month, today, {})
    booked = _booked_dates(ctx["first_ad"], ctx["last_ad"])
    for week in ctx["weeks"]:
        for cell in week:
            cell["booked"] = cell.get("date") in booked
    return ctx


PAGE = 24
PLACEHOLDER_CATS = ["Wedding", "Engagement", "Haldi & Mehendi", "Reception", "Bratabandha", "Pasni",
                    "Product shoot", "Business reel", "Wedding", "Reception", "Pasni", "Documentary"]


def _photo(g):
    return {"url": g.image.url, "title": g.title or g.get_category_display(), "label": g.get_category_display(),
            "cat": g.category}


def _gallery_page(cat="", page=1):
    qs = GalleryImage.objects.all()
    if cat:
        qs = qs.filter(category=cat)
    start = (page - 1) * PAGE
    rows = list(qs[start:start + PAGE + 1])
    return [_photo(g) for g in rows[:PAGE]], len(rows) > PAGE


def home(request):
    all_photos = list(GalleryImage.objects.all()[:60])
    latest = {}
    for g in all_photos:
        latest.setdefault(g.category, g.image.url)
    featured = [_photo(g) for g in all_photos if g.featured][:12]
    photos, more = _gallery_page()
    cats = []
    for g in all_photos:
        if (g.category, g.get_category_display()) not in cats:
            cats.append((g.category, g.get_category_display()))
    fan = [_photo(g) for g in all_photos[:5]]
    return render(request, "public/home.html", {
        "assets": {a.slot: a for a in SiteAsset.objects.all()},
        "events": [{"key": k, "name": n, "text": t, "img": latest.get(k, "")} for k, n, t in EVENT_ROWS],
        "tiles": [{"name": n, "text": t, "img": latest.get(k, ""), "delay": (i % 4) * 70}
                  for i, (k, n, t) in enumerate(BUSINESS_TILES)],
        "gallery": featured,                     # pinned sideways "stories"
        "photos": photos, "more": more, "next_page": 2, "cat": "", "cats": cats,
        "placeholders": PLACEHOLDER_CATS,        # shown in the sample gallery until photos are uploaded
        "fan": fan or [{"title": c, "url": ""} for c in ["Wedding", "Haldi", "Reception", "Pasni", "Product"]],
        "strip": [_photo(g) for g in all_photos[:16]],
        "packages": Package.objects.filter(category="event", is_active=True),
        "form": EnquiryForm(),
        **_calendar(request),
    })


def gallery_partial(request):
    """HTMX: filter the sample gallery by type, or load the next 12 photos."""
    cat = request.GET.get("cat", "")
    try:
        page = max(1, int(request.GET.get("page", 1)))
    except ValueError:
        page = 1
    photos, more = _gallery_page(cat, page)
    return render(request, "public/_gallery.html", {
        "photos": photos, "more": more, "next_page": page + 1, "cat": cat, "append": page > 1})


def packages_partial(request, category):
    category = category if category in ("event", "business") else "event"
    return render(request, "public/_packages.html",
                  {"packages": Package.objects.filter(category=category, is_active=True)})


def calendar_partial(request):
    return render(request, "public/_calendar.html", _calendar(request))


def day_partial(request):
    try:
        day = datetime.date.fromisoformat(request.GET.get("d", ""))
    except ValueError:
        return render(request, "public/_day.html", {"day": None})
    return render(request, "public/_day.html", {"day": day, "booked": day in _booked_dates(day, day)})


@require_POST
def enquiry(request):
    form = EnquiryForm(request.POST)
    if form.is_valid():
        if form.cleaned_data.get("website"):  # filled in by a spam bot: pretend it worked
            return render(request, "public/_enquiry.html", {"sent": form.instance, "bot": True})
        booking = form.save(commit=False)
        booking.status = "enquiry"
        booking.event_name = f"{booking.get_event_type_display()} · {booking.client_name}"
        booking.save()
        notify_new_enquiry(request, booking)
        summary = (f"Namaste, I just sent a booking request on your website.\n"
                   f"Name: {booking.client_name}\nEvent: {booking.get_event_type_display()}\n"
                   f"Date: {B.fmt_en(booking.event_date)} B.S. ({booking.event_date:%d %b %Y})\nLocation: {booking.location}")
        return render(request, "public/_enquiry.html", {"sent": booking, "summary": summary})
    return render(request, "public/_enquiry.html", {"form": form})


def notify_new_enquiry(request, booking):
    """Email the studio (and the client, if they gave an email). Silent if email is not set up yet."""
    from django.core.mail import send_mail
    studio_email = settings.STUDIO.get("email")
    link = request.build_absolute_uri(f"/studio/bookings/{booking.pk}/edit/")
    body = (f"New booking request\n\nName: {booking.client_name}\nPhone: {booking.phone}\nEmail: {booking.email or '-'}\n"
            f"Event: {booking.get_event_type_display()}\nPackage: {booking.package or 'Not sure yet'}\n"
            f"Date: {B.fmt_en(booking.event_date, True)} B.S. ({booking.event_date:%d %B %Y})\nTime: {booking.start_time or '-'}\nLocation: {booking.location}\n"
            f"Notes: {booking.notes or '-'}\n\nOpen it: {link}")
    if studio_email:
        send_mail(f"New booking request: {booking.client_name}, {booking.event_date:%d %b}", body,
                  None, [studio_email], fail_silently=True)
    if booking.email:
        send_mail(f"We received your booking request · {settings.STUDIO['name']}",
                  f"Namaste {booking.client_name},\n\nThank you for choosing {settings.STUDIO['name']}. "
                  f"We received your request for {B.fmt_en(booking.event_date, True)} B.S. ({booking.event_date:%d %B %Y}) and will call you on {booking.phone} "
                  f"within a day to confirm.\n\nYour date is held once the advance is received.\n\n"
                  f"{settings.STUDIO['name']}\n{settings.STUDIO['address']}\n{settings.STUDIO['phone']}",
                  None, [booking.email], fail_silently=True)


def robots(request):
    from django.http import HttpResponse
    return HttpResponse(
        "User-agent: *\nDisallow: /studio/\nDisallow: /admin/\nDisallow: /p/\n"
        f"Sitemap: https://{settings.SITE_DOMAIN}/sitemap.xml\n", content_type="text/plain")


def sitemap(request):
    # Only the public homepage. Wedding cards are private to the families and are not listed.
    from django.http import HttpResponse
    return HttpResponse(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
        f"<url><loc>https://{settings.SITE_DOMAIN}/</loc><changefreq>weekly</changefreq></url></urlset>",
        content_type="application/xml")


def bs_to_ad(request):
    """Small helper for the Nepali date picker: shows the English date under it."""
    from django.http import HttpResponse

    from . import bs as B
    try:
        day = B.to_ad(request.GET["y"], request.GET["m"], request.GET["d"])
        return HttpResponse(day.strftime("%A, %-d %B %Y"))
    except Exception:
        return HttpResponse("")

import datetime
from collections import defaultdict

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Sum
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from . import bs as B
from . import cal
from .forms import BookingForm, GalleryForm, InvoiceForm, InvoiceItemForm, PackageForm
from .models import Booking, GalleryImage, Invoice, InvoiceItem, Package, SiteAsset


def _hx(request):
    return request.headers.get("HX-Request") == "true"


def _calendar(request):
    today = timezone.localdate()
    year, month = cal.read_month(request, today)
    from . import bs as B
    first = B.month_first_ad(year, month)
    last = first + datetime.timedelta(days=B.days_in_month(year, month) - 1)
    by_date = defaultdict(list)
    for b in Booking.objects.filter(event_date__range=(first, last)).exclude(status="cancelled"):
        by_date[b.event_date].append(b)
    return cal.month_context(year, month, today, by_date)


# ---------- Overview ----------

@login_required
def overview(request):
    today = timezone.localdate()
    live = Booking.objects.filter(status__in=["confirmed", "completed"])
    from . import bs as B
    now = B.to_bs(today)
    m_first = B.month_first_ad(now.year, now.month)
    m_last = m_first + datetime.timedelta(days=B.days_in_month(now.year, now.month) - 1)
    month = live.filter(event_date__range=(m_first, m_last))
    sums = month.aggregate(total=Sum("total_cost"), advance=Sum("advance"))
    due = live.aggregate(total=Sum("total_cost"), advance=Sum("advance"))
    return render(request, "dash/overview.html", {
        "nav": "overview", "today": today, "month_label": f"{B.MONTHS_NP[now.month - 1]} ({B.MONTHS_EN[now.month - 1]})",
        "month_count": month.count(),
        "month_total": sums["total"] or 0,
        "month_advance": sums["advance"] or 0,
        "balance_due": (due["total"] or 0) - (due["advance"] or 0),
        "enquiries": Booking.objects.filter(status="enquiry").order_by("-created")[:8],
        "upcoming": live.filter(event_date__gte=today)[:6],
        "modes": AVAIL_MODES,
        "av": _avail_month(request),
        **_calendar(request),
    })


@login_required
def calendar_partial(request):
    return render(request, "dash/_calendar.html", _calendar(request))


# ---------- Bookings ----------

@login_required
def bookings(request):
    today = timezone.localdate()
    q, status, when = request.GET.get("q", "").strip(), request.GET.get("status", ""), request.GET.get("when", "upcoming")
    rows = Booking.objects.select_related("package")
    if q:
        rows = rows.filter(Q(client_name__icontains=q) | Q(phone__icontains=q) | Q(event_name__icontains=q)
                           | Q(location__icontains=q) | Q(email__icontains=q))
    if status:
        rows = rows.filter(status=status)
    if when == "upcoming":
        rows = rows.filter(event_date__gte=today)
    elif when == "past":
        rows = rows.filter(event_date__lt=today).order_by("-event_date")
    ctx = {"nav": "bookings", "rows": rows, "q": q, "status": status, "when": when, "statuses": Booking.STATUS}
    return render(request, "dash/_booking_rows.html" if _hx(request) else "dash/bookings.html", ctx)


@login_required
def booking_edit(request, pk=None):
    booking = get_object_or_404(Booking, pk=pk) if pk else None
    initial = {"event_date": request.GET.get("date")} if not pk and request.GET.get("date") else None
    form = BookingForm(request.POST or None, instance=booking, initial=initial)
    if request.method == "POST" and form.is_valid():
        booking = form.save()
        messages.success(request, f"Saved booking for {booking.client_name}.")
        return redirect("bookings")
    return render(request, "dash/form.html", {
        "nav": "bookings", "form": form, "title": "Edit booking" if pk else "New booking", "cancel": "bookings",
        "is_booking": True, "obj": booking,
        "prices": {p.pk: p.price for p in Package.objects.all()},
    })


@login_required
def booking_conflict(request):
    """HTMX: list the other bookings on the chosen date."""
    from .bsfields import bs_from_query
    day = bs_from_query(request.GET, "event_date")
    if not day:
        return HttpResponse("")
    others = Booking.objects.filter(event_date=day).exclude(status="cancelled")
    if request.GET.get("exclude", "").isdigit():
        others = others.exclude(pk=int(request.GET["exclude"]))
    full = sum(1 for b in others if b.holds_date) >= settings.MAX_EVENTS_PER_DAY
    return render(request, "dash/_conflict.html", {"day": day, "others": others, "full": full})


@login_required
@require_POST
def booking_status(request, pk, status):
    booking = get_object_or_404(Booking, pk=pk)
    if status in dict(Booking.STATUS):
        booking.status = status
        booking.save(update_fields=["status"])
    if _hx(request):
        return render(request, "dash/_enquiry_row.html", {"b": booking, "done": True})
    return redirect("bookings")


@login_required
@require_POST
def booking_delete(request, pk):
    get_object_or_404(Booking, pk=pk).delete()
    messages.success(request, "Booking deleted.")
    return redirect("bookings")


@login_required
def booking_bill(request, pk):
    b = get_object_or_404(Booking.objects.select_related("package"), pk=pk)
    times = " to ".join(t.strftime("%I:%M %p").lstrip("0") for t in (b.start_time, b.end_time) if t)
    desc = b.event_name + (f" ({b.package.name} package)" if b.package else "")
    return render(request, "dash/bill.html", {
        "title": "Event bill", "number": b.bill_no, "date": timezone.localdate(),
        "to": [b.client_name, b.phone, b.email],
        "meta": [("Event", b.event_name), ("Type", b.get_event_type_display()),
                 ("Date", f"{B.fmt_np(b.event_date)} ({b.event_date:%d %b %Y})"), ("Time", times or "To be confirmed"),
                 ("Venue", b.location)],
        "lines": [{"desc": desc, "qty": 1, "rate": b.total_cost, "amount": b.total_cost}],
        "extras": b.package.include_list if b.package else [],
        "total": b.total_cost, "paid": b.advance, "paid_label": "Advance received", "balance": b.balance,
        "terms": settings.STUDIO["bill_terms"], "back": "bookings",
    })


# ---------- Invoices (social media management and other business work) ----------

@login_required
def invoices(request):
    return render(request, "dash/invoices.html", {"nav": "invoices", "rows": Invoice.objects.prefetch_related("items")})


@login_required
def invoice_edit(request, pk=None):
    invoice = get_object_or_404(Invoice, pk=pk) if pk else None
    form = InvoiceForm(request.POST or None, instance=invoice)
    if request.method == "POST" and form.is_valid():
        invoice = form.save()
        return redirect("invoice_detail", pk=invoice.pk)
    return render(request, "dash/form.html", {
        "nav": "invoices", "form": form, "title": "Edit bill details" if pk else "New business bill",
        "cancel": "invoices", "hint": "" if pk else "Save the client first. You add the services on the next screen."})


@login_required
def invoice_detail(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    return render(request, "dash/invoice_detail.html", {"nav": "invoices", "inv": invoice, "item_form": InvoiceItemForm()})


@login_required
@require_POST
def item_add(request, pk):
    invoice = get_object_or_404(Invoice, pk=pk)
    form = InvoiceItemForm(request.POST)
    if form.is_valid():
        item = form.save(commit=False)
        item.invoice = invoice
        item.save()
        form = InvoiceItemForm()
    return render(request, "dash/_invoice_items.html", {"inv": invoice, "item_form": form})


@login_required
@require_POST
def item_delete(request, pk):
    item = get_object_or_404(InvoiceItem, pk=pk)
    invoice = item.invoice
    item.delete()
    return render(request, "dash/_invoice_items.html", {"inv": invoice, "item_form": InvoiceItemForm()})


@login_required
@require_POST
def invoice_delete(request, pk):
    get_object_or_404(Invoice, pk=pk).delete()
    messages.success(request, "Bill deleted.")
    return redirect("invoices")


@login_required
def invoice_bill(request, pk):
    inv = get_object_or_404(Invoice, pk=pk)
    meta = []
    if inv.period_start and inv.period_end:
        meta.append(("Service period", f"{B.fmt_np(inv.period_start, False)} to {B.fmt_np(inv.period_end, False)} "
                                       f"({inv.period_start:%d %b} to {inv.period_end:%d %b %Y})"))
    return render(request, "dash/bill.html", {
        "title": "Service bill", "number": inv.number, "date": inv.issued,
        "to": [inv.business_name, inv.client_name, inv.address, inv.phone, inv.email], "meta": meta,
        "lines": [{"desc": i.description, "qty": i.quantity, "rate": i.rate, "amount": i.amount} for i in inv.items.all()],
        "subtotal": inv.subtotal, "discount": inv.discount, "total": inv.total, "paid": inv.paid,
        "paid_label": "Amount received", "balance": inv.balance, "terms": inv.notes, "back": "invoices",
    })


# ---------- Packages ----------

@login_required
def packages(request):
    return render(request, "dash/packages.html", {"nav": "packages", "rows": Package.objects.all()})


@login_required
def package_edit(request, pk=None):
    package = get_object_or_404(Package, pk=pk) if pk else None
    form = PackageForm(request.POST or None, request.FILES or None, instance=package)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Package saved. It is live on the website." if form.instance.is_active else "Package saved (hidden).")
        return redirect("packages")
    return render(request, "dash/form.html", {
        "nav": "packages", "form": form, "title": "Edit package" if pk else "New package", "cancel": "packages"})


@login_required
@require_POST
def package_delete(request, pk):
    get_object_or_404(Package, pk=pk).delete()
    messages.success(request, "Package deleted.")
    return redirect("packages")


# ---------- Media: homepage photo slots and gallery ----------

@login_required
def media(request):
    current = {a.slot: a for a in SiteAsset.objects.all()}
    slots = [{"key": k, "name": n, "help": h, "asset": current.get(k)} for k, n, h in SiteAsset.SLOTS]
    return render(request, "dash/media.html", {
        "nav": "media", "slots": slots, "gallery": GalleryImage.objects.all(), "gallery_form": GalleryForm()})


@login_required
@require_POST
def asset_upload(request, slot):
    if slot in dict(SiteAsset._meta.get_field("slot").choices) and request.FILES.get("file"):
        asset = SiteAsset.objects.filter(slot=slot).first() or SiteAsset(slot=slot)
        asset.file = request.FILES["file"]
        try:
            asset.full_clean()
            asset.save()
            messages.success(request, f"{asset.get_slot_display()} updated on the website.")
        except Exception:
            messages.error(request, "Use a PNG, JPG, WebP, MP4 or WebM file.")
    return redirect("media")


@login_required
@require_POST
def asset_clear(request, slot):
    SiteAsset.objects.filter(slot=slot).delete()
    return redirect("media")


@login_required
@require_POST
def gallery_add(request):
    """Upload one or many photos at once, all with the same type."""
    from django import forms as f
    category = request.POST.get("category", "wedding")
    if category not in dict(GalleryImage._meta.get_field("category").choices):
        category = "wedding"
    title, featured = request.POST.get("title", "").strip(), bool(request.POST.get("featured"))
    field, added = f.ImageField(), 0
    for upload in request.FILES.getlist("images"):
        try:
            GalleryImage.objects.create(image=field.clean(upload), category=category, title=title, featured=featured)
            added += 1
        except f.ValidationError:
            messages.error(request, f"{upload.name} is not a photo and was skipped.")
    if added:
        messages.success(request, f"{added} photo{'s' if added > 1 else ''} added to the website.")
    elif not request.FILES.getlist("images"):
        messages.error(request, "Choose at least one photo to upload.")
    return redirect("gallery_manage")


@login_required
@require_POST
def gallery_delete(request, pk):
    photo = get_object_or_404(GalleryImage, pk=pk)
    photo.image.delete(save=False)
    photo.delete()
    return HttpResponse("")  # HTMX removes the card


# ---------- Availability (what the website calendar shows) ----------

AVAIL_MODES = [("full", "Booked"), ("limited", "Partly booked"), ("reserved", "Reserved"), ("pending", "Pending"),
               ("free", "Available"), ("auto", "Clear mark")]


def _avail_cell(day, today, states, manual, counts):
    return {"date": day, "state": states.get(day, ""), "manual": manual.get(day, ""), "count": counts.get(day, 0),
            "past": day < today}


def _avail_month(request):
    from collections import Counter

    from .availability import day_states, manual_states
    today = timezone.localdate()
    year, month = cal.read_month(request, today)
    ctx = cal.month_context(year, month, today, {})
    first, last = ctx["first_ad"], ctx["last_ad"]
    states, manual = day_states(first, last), manual_states(first, last)
    counts = Counter(Booking.objects.filter(event_date__range=(first, last), status__in=["confirmed", "completed"])
                     .values_list("event_date", flat=True))
    for week in ctx["weeks"]:
        for c in week:
            if c.get("in_month"):
                c.update(_avail_cell(c["date"], today, states, manual, counts))
    return ctx


@login_required
def availability(request):
    from .models import DayStatus
    av = _avail_month(request)
    if _hx(request):
        return render(request, "dash/_avail_month.html", {"av": av})
    marked = DayStatus.objects.filter(date__gte=timezone.localdate()).exclude(status=DayStatus.FREE)[:40]
    return render(request, "dash/availability.html", {"nav": "availability", "modes": AVAIL_MODES, "marked": marked, "av": av})


@login_required
@require_POST
def availability_set(request):
    """HTMX: mark one date with the chosen mode and return its updated cell."""
    from .availability import day_states, manual_states
    from .models import DayStatus
    try:
        day = datetime.date.fromisoformat(request.POST.get("date", ""))
    except ValueError:
        return HttpResponse(status=400)
    mode = request.POST.get("mode", "full")
    if mode == "auto":
        DayStatus.objects.filter(date=day).delete()
    elif mode in dict(DayStatus.STATUS):
        DayStatus.objects.update_or_create(date=day, defaults={"status": mode})
    if request.POST.get("from") == "list":
        return HttpResponse("")
    today = timezone.localdate()
    count = Booking.objects.filter(event_date=day, status__in=["confirmed", "completed"]).count()
    c = _avail_cell(day, today, day_states(day, day), manual_states(day, day), {day: count})
    c.update({"in_month": True, "bs_day": B.np_num(B.to_bs(day).day), "today": day == today})
    return render(request, "dash/_avail_cell.html", {"c": c})

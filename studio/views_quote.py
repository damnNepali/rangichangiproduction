from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import bs as B
from .forms import QuotationEventForm, QuotationForm, QuotationItemForm
from .models import Booking, Package, Quotation, QuotationEvent, QuotationItem
from .quote_pdf import build_quotation_pdf
from .templatetags.rc import npr


@login_required
def quotes(request):
    return render(request, "dash/quotes.html", {
        "nav": "quotes", "rows": Quotation.objects.prefetch_related("items", "events")})


@login_required
def quote_edit(request, pk=None):
    q = get_object_or_404(Quotation, pk=pk) if pk else None
    initial = None
    if not pk and request.GET.get("booking"):
        b = Booking.objects.filter(pk=request.GET["booking"]).first()
        if b:
            initial = {"client_name": b.client_name, "phone": b.phone, "email": b.email, "package": b.package_id,
                       "event_name": b.get_event_type_display(), "event_date": b.event_date,
                       "event_start": b.start_time, "event_end": b.end_time, "event_location": b.location}
    form = QuotationForm(request.POST or None, instance=q, initial=initial)
    if request.method == "POST" and form.is_valid():
        q = form.save()
        messages.success(request, f"Quotation {q.number} saved.")
        return redirect("quote_detail", pk=q.pk)
    return render(request, "dash/form.html", {
        "nav": "quotes", "form": form, "title": f"Edit {q.number}" if q else "New quotation", "cancel": "quotes",
        "hint": "" if q else "Pick a package to copy what it includes. The Karizma album and complimentary drone "
                             "lines are added for you; change or remove them on the next screen.",
        "pkgdata": {p.pk: p.includes for p in Package.objects.all()},
    })


@login_required
def quote_detail(request, pk):
    q = get_object_or_404(Quotation, pk=pk)
    return render(request, "dash/quote_detail.html", {
        "nav": "quotes", "q": q, "event_form": QuotationEventForm(), "item_form": QuotationItemForm(),
        "statuses": Quotation.STATUS, "wa_text": _whatsapp_text(request, q)})


def _whatsapp_text(request, q):
    lines = [f"Namaste {q.client_name}, here is your quotation from RangiChangi Production ({q.number}).",
             f"Total: {npr(q.total)}", f"Advance to confirm ({q.advance_percent}%): {npr(q.advance_amount)}"]
    for e in q.events.all():
        lines.append(f"{e.name}: {B.fmt_en(e.date)} B.S. ({e.date:%d %b %Y}), {e.location}")
    lines.append("The PDF is attached. Call us on 9700671603 for any change.")
    return "\n".join(lines)


def _part(request, q, which, form=None, editing=None, edit_form=None):
    ctx = {"q": q, "editing": editing, "edit_form": edit_form}
    if which == "events":
        return render(request, "dash/_quote_events.html", {**ctx, "event_form": form or QuotationEventForm()})
    return render(request, "dash/_quote_items.html", {**ctx, "item_form": form or QuotationItemForm()})


@login_required
def quote_item_edit(request, pk):
    """HTMX: turn one price line into inputs, then save it."""
    item = get_object_or_404(QuotationItem, pk=pk)
    form = QuotationItemForm(request.POST or None, instance=item, prefix=f"i{pk}")
    if request.method == "POST" and form.is_valid():
        form.save()
        return _part(request, item.quotation, "items")
    return _part(request, item.quotation, "items", editing=pk, edit_form=form)


@login_required
def quote_event_edit(request, pk):
    event = get_object_or_404(QuotationEvent, pk=pk)
    form = QuotationEventForm(request.POST or None, instance=event, prefix=f"e{pk}")
    if request.method == "POST" and form.is_valid():
        form.save()
        return _part(request, event.quotation, "events")
    return _part(request, event.quotation, "events", editing=pk, edit_form=form)


@login_required
def quote_part(request, pk, which):
    """HTMX: redraw the events or price table (used by Cancel)."""
    return _part(request, get_object_or_404(Quotation, pk=pk), "events" if which == "events" else "items")


@login_required
@require_POST
def quote_event_add(request, pk):
    q = get_object_or_404(Quotation, pk=pk)
    form = QuotationEventForm(request.POST)
    if form.is_valid():
        e = form.save(commit=False)
        e.quotation = q
        e.save()
        form = None
    return _part(request, q, "events", form)


@login_required
@require_POST
def quote_event_delete(request, pk):
    e = get_object_or_404(QuotationEvent, pk=pk)
    q = e.quotation
    e.delete()
    return _part(request, q, "events")


@login_required
@require_POST
def quote_item_add(request, pk):
    q = get_object_or_404(Quotation, pk=pk)
    form = QuotationItemForm(request.POST)
    if form.is_valid():
        i = form.save(commit=False)
        i.quotation = q
        i.save()
        form = None
    return _part(request, q, "items", form)


@login_required
@require_POST
def quote_item_delete(request, pk):
    i = get_object_or_404(QuotationItem, pk=pk)
    q = i.quotation
    i.delete()
    return _part(request, q, "items")


@login_required
@require_POST
def quote_status(request, pk, status):
    q = get_object_or_404(Quotation, pk=pk)
    if status in dict(Quotation.STATUS):
        q.status = status
        q.save(update_fields=["status"])
        messages.success(request, f"Marked {q.get_status_display().lower()}.")
    return redirect("quote_detail", pk=pk)


@login_required
@require_POST
def quote_to_booking(request, pk):
    """Turn an accepted quotation into a confirmed booking on the first event's date."""
    q = get_object_or_404(Quotation, pk=pk)
    first = q.events.first()
    if not first:
        messages.error(request, "Add at least one event before making a booking.")
        return redirect("quote_detail", pk=pk)
    if q.booking:
        return redirect("booking_edit", pk=q.booking.pk)
    kind = "wedding" if q.side != "na" else "other"
    b = Booking.objects.create(
        client_name=q.client_name, phone=q.phone, email=q.email, location=first.location,
        event_name=q.title + (f" · {q.couple}" if q.couple else ""), event_type=kind, event_date=first.date,
        start_time=first.start_time, end_time=first.end_time, package=q.package, total_cost=q.total, advance=0,
        status="confirmed", notes=f"From quotation {q.number}. Events: " + "; ".join(
            f"{e.name} {B.fmt_en(e.date)}" for e in q.events.all()))
    q.booking, q.status = b, "accepted"
    q.save(update_fields=["booking", "status"])
    messages.success(request, "Booking created. Enter the advance when you receive it.")
    return redirect("booking_edit", pk=b.pk)


@login_required
def quote_pdf(request, pk):
    q = get_object_or_404(Quotation, pk=pk)
    pdf = build_quotation_pdf(q)
    resp = HttpResponse(pdf, content_type="application/pdf")
    name = f"Quotation-{q.number}-{q.client_name}".replace(" ", "-")
    disposition = "inline" if request.GET.get("view") else "attachment"
    resp["Content-Disposition"] = f'{disposition}; filename="{name}.pdf"'
    return resp


@login_required
@require_POST
def quote_delete(request, pk):
    get_object_or_404(Quotation, pk=pk).delete()
    messages.success(request, "Quotation deleted.")
    return redirect("quotes")

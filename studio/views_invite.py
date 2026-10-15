import datetime

from django import forms
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Q, Sum
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import InvitationEventForm, InvitationForm, RSVPForm
from .invite_text import DEFAULT_EN, TEXT
from .models import RSVP, Invitation, InvitationEvent, InvitationPhoto


# ---------- The public invitation card: /ram-weds-sita/ ----------

def invite(request, slug):
    inv = get_object_or_404(Invitation, slug=slug)
    if not inv.is_live and not request.user.is_staff:
        raise Http404
    t = TEXT[inv.language]
    events = list(inv.events.all())
    for e in events:
        e.label_local = t["kinds"][e.kind] if e.kind != "other" else (e.title or t["kinds"]["other"])
        e.label_en = e.title or e.get_kind_display()
        e.cal = e.calendar_url(inv)
    main = next((e for e in events if e.kind == "wedding"), events[0] if events else None)
    countdown = timezone.make_aware(main.starts()).isoformat() if main else ""
    cover = request.build_absolute_uri(inv.cover_photo.url) if inv.cover_photo else ""
    return render(request, "public/invite.html", {
        "inv": inv, "t": t, "events": events, "main": main, "countdown": countdown, "og_image": cover,
        "message_local": inv.message_np or t["message"], "message_en": inv.message_en or DEFAULT_EN,
        "photos": inv.photos.all(), "wishes": inv.rsvps.exclude(message="")[:40],
        "form": RSVPForm(initial={"name": request.GET.get("to", "").strip()[:60]}),
        "to": request.GET.get("to", "").strip()[:60],
        "url": request.build_absolute_uri(inv.get_absolute_url()),
    })


@require_POST
def rsvp(request, slug):
    inv = get_object_or_404(Invitation, slug=slug, rsvp_open=True)
    form = RSVPForm(request.POST)
    if form.is_valid():
        answer = form.save(commit=False)
        answer.invitation = inv
        answer.save()
        return render(request, "public/_rsvp.html", {"inv": inv, "t": TEXT[inv.language], "sent": answer})
    return render(request, "public/_rsvp.html", {"inv": inv, "t": TEXT[inv.language], "form": form})


# ---------- Studio dashboard ----------

@login_required
def invites(request):
    rows = Invitation.objects.annotate(
        n_rsvp=Count("rsvps", distinct=True),
        n_guests=Sum("rsvps__guests", filter=Q(rsvps__attending="yes")),
    ).prefetch_related("events")
    return render(request, "dash/invites.html", {"nav": "invites", "rows": rows})


@login_required
def invite_edit(request, pk=None):
    inv = get_object_or_404(Invitation, pk=pk) if pk else None
    initial = None
    if not pk and request.GET.get("booking"):
        from .models import Booking
        b = Booking.objects.filter(pk=request.GET["booking"]).first()
        if b:
            initial = {"booking": b.pk, "wedding_date": b.event_date, "wedding_time": b.start_time, "wedding_venue": b.location}
    form = InvitationForm(request.POST or None, request.FILES or None, instance=inv, initial=initial)
    if request.method == "POST" and form.is_valid():
        inv = form.save()
        messages.success(request, f"Saved. The card is at /{inv.slug}/")
        return redirect("invite_detail", pk=inv.pk)
    return render(request, "dash/form.html", {
        "nav": "invites", "form": form, "title": "Edit invitation" if pk else "New wedding invitation",
        "cancel": "invites", "hint": "" if pk else "Add the couple and the two main dates. "
                                                    "Mehendi, haldi, reception and photos come on the next screen."})


@login_required
def invite_detail(request, pk):
    inv = get_object_or_404(Invitation, pk=pk)
    answers = inv.rsvps.all()
    return render(request, "dash/invite_detail.html", {
        "nav": "invites", "inv": inv, "event_form": InvitationEventForm(), "answers": answers,
        "coming": sum(a.guests for a in answers if a.attending == "yes"),
        "url": request.build_absolute_uri(inv.get_absolute_url()),
    })


def _events(request, inv, form=None):
    return render(request, "dash/_invite_events.html", {"inv": inv, "event_form": form or InvitationEventForm()})


@login_required
@require_POST
def invite_event_add(request, pk):
    inv = get_object_or_404(Invitation, pk=pk)
    form = InvitationEventForm(request.POST)
    if form.is_valid():
        event = form.save(commit=False)
        event.invitation = inv
        event.save()
        form = None
    return _events(request, inv, form)


@login_required
@require_POST
def invite_event_delete(request, pk):
    event = get_object_or_404(InvitationEvent, pk=pk)
    inv = event.invitation
    event.delete()
    return _events(request, inv)


@login_required
@require_POST
def invite_photos_add(request, pk):
    inv = get_object_or_404(Invitation, pk=pk)
    field, added = forms.ImageField(), 0
    for f in request.FILES.getlist("images"):
        try:
            InvitationPhoto.objects.create(invitation=inv, image=field.clean(f))
            added += 1
        except forms.ValidationError:
            messages.error(request, f"{f.name} is not a photo and was skipped.")
    if added:
        messages.success(request, f"{added} photo{'s' if added > 1 else ''} added.")
    return redirect("invite_detail", pk=pk)


@login_required
@require_POST
def invite_photo_delete(request, pk):
    get_object_or_404(InvitationPhoto, pk=pk).delete()
    return HttpResponse("")


@login_required
@require_POST
def rsvp_delete(request, pk):
    get_object_or_404(RSVP, pk=pk).delete()
    return HttpResponse("")


@login_required
@require_POST
def invite_delete(request, pk):
    get_object_or_404(Invitation, pk=pk).delete()
    messages.success(request, "Invitation deleted.")
    return redirect("invites")

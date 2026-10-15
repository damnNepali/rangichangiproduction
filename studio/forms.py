from django import forms
from django.urls import reverse

from .bsfields import BSDatesMixin

from .models import Booking, GalleryImage, Invoice, InvoiceItem, Package

DATE = {"type": "date"}
TIME = {"type": "time"}


class BookingForm(BSDatesMixin, forms.ModelForm):
    class Meta:
        model = Booking
        fields = ["client_name", "phone", "email", "event_name", "event_type", "event_date", "start_time",
                  "end_time", "location", "package", "total_cost", "advance", "status", "notes"]
        widgets = {
            "event_date": forms.DateInput(attrs=DATE, format="%Y-%m-%d"),
            "start_time": forms.TimeInput(attrs=TIME), "end_time": forms.TimeInput(attrs=TIME),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # HTMX: as soon as a date is picked, show what else is on that day.
        url = reverse("booking_conflict") + (f"?exclude={self.instance.pk}" if self.instance.pk else "")
        self.fields["event_date"].widget.attrs.update({
            "hx-get": url, "hx-trigger": "change", "hx-target": "#conflict", "hx-include": "closest .bsdate"})

    def clean(self):
        data = super().clean()
        if data.get("advance", 0) > data.get("total_cost", 0):
            self.add_error("advance", "Advance cannot be more than the total cost.")
        return data


class EnquiryForm(BSDatesMixin, forms.ModelForm):
    """The public booking request. Saved as a booking with status Enquiry for the studio to confirm."""
    website = forms.CharField(required=False, label="Leave this empty")  # spam trap: people never see it

    class Meta:
        model = Booking
        fields = ["client_name", "phone", "email", "event_type", "package", "event_date", "start_time", "location", "notes"]
        labels = {"client_name": "Your name", "phone": "Phone / WhatsApp", "email": "Email (optional)",
                  "event_type": "What are we shooting?", "package": "Package (optional)", "event_date": "Date",
                  "start_time": "Start time (optional)", "location": "Venue / location", "notes": "Anything we should know?"}
        widgets = {"event_date": forms.DateInput(attrs=DATE, format="%Y-%m-%d"), "start_time": forms.TimeInput(attrs=TIME),
                   "notes": forms.Textarea(attrs={"rows": 3}),
                   "phone": forms.TextInput(attrs={"inputmode": "tel", "autocomplete": "tel"}),
                   "client_name": forms.TextInput(attrs={"autocomplete": "name"})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["package"].queryset = Package.objects.filter(is_active=True)
        self.fields["package"].empty_label = "Not sure yet"

    def clean_phone(self):
        phone = "".join(ch for ch in self.cleaned_data["phone"] if ch.isdigit() or ch == "+")
        if len(phone.lstrip("+")) < 7:
            raise forms.ValidationError("Enter a phone number we can call.")
        return phone

    def clean_event_date(self):
        import datetime
        from django.utils import timezone
        day = self.cleaned_data["event_date"]
        if day < timezone.localdate():
            raise forms.ValidationError("Choose a date from today onwards.")
        if day > timezone.localdate() + datetime.timedelta(days=730):
            raise forms.ValidationError("We take bookings up to two years ahead.")
        return day


class PackageForm(forms.ModelForm):
    class Meta:
        model = Package
        fields = ["category", "name", "tagline", "price", "unit", "image", "includes", "order", "is_active"]
        widgets = {"includes": forms.Textarea(attrs={"rows": 6})}


class InvoiceForm(BSDatesMixin, forms.ModelForm):
    class Meta:
        model = Invoice
        fields = ["business_name", "client_name", "phone", "email", "address", "issued", "period_start",
                  "period_end", "discount", "paid", "notes"]
        widgets = {
            "issued": forms.DateInput(attrs=DATE, format="%Y-%m-%d"),
            "period_start": forms.DateInput(attrs=DATE, format="%Y-%m-%d"),
            "period_end": forms.DateInput(attrs=DATE, format="%Y-%m-%d"),
            "notes": forms.Textarea(attrs={"rows": 2}),
        }


class InvoiceItemForm(forms.ModelForm):
    class Meta:
        model = InvoiceItem
        fields = ["description", "quantity", "rate"]


class GalleryForm(forms.ModelForm):
    class Meta:
        model = GalleryImage
        fields = ["image", "category", "title", "featured"]


# ---------------- Wedding invitations ----------------
from django.utils.text import slugify  # noqa: E402

from .models import RESERVED_SLUGS, RSVP, Invitation, InvitationEvent  # noqa: E402


class InvitationForm(BSDatesMixin, forms.ModelForm):
    # Asked only when the card is first created; they become its first two ceremonies.
    wedding_date = forms.DateField(label="Wedding date", widget=forms.DateInput(attrs=DATE))
    wedding_time = forms.TimeField(label="Wedding time", required=False, widget=forms.TimeInput(attrs=TIME))
    wedding_venue = forms.CharField(label="Wedding venue", max_length=120)
    wedding_address = forms.CharField(label="Wedding venue address", max_length=200, required=False)
    engagement_date = forms.DateField(label="Engagement date", required=False, widget=forms.DateInput(attrs=DATE))
    engagement_time = forms.TimeField(label="Engagement time", required=False, widget=forms.TimeInput(attrs=TIME))
    engagement_venue = forms.CharField(label="Engagement venue", max_length=120, required=False)

    EXTRA = ["wedding_date", "wedding_time", "wedding_venue", "wedding_address",
             "engagement_date", "engagement_time", "engagement_venue"]

    class Meta:
        model = Invitation
        fields = ["groom_name", "bride_name", "groom_name_np", "bride_name_np", "groom_parents", "bride_parents",
                  "cover_photo", "groom_photo", "bride_photo", "music", "language", "theme", "message_np",
                  "message_en", "family_phone", "slug", "booking", "rsvp_open", "is_live"]
        widgets = {"message_np": forms.Textarea(attrs={"rows": 3}), "message_en": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            for name in self.EXTRA:
                del self.fields[name]
        self.fields["booking"].queryset = self.fields["booking"].queryset.filter(event_type="wedding")

    def clean_slug(self):
        slug = slugify(self.cleaned_data.get("slug", ""))
        if slug in RESERVED_SLUGS:
            raise forms.ValidationError("That address is used by the website. Choose another.")
        return slug

    def clean(self):
        data = super().clean()
        if data.get("engagement_date") and not data.get("engagement_venue"):
            self.add_error("engagement_venue", "Add the engagement venue, or clear the engagement date.")
        return data

    def save(self, commit=True):
        creating = self.instance.pk is None
        invitation = super().save(commit=True)
        if creating:
            d = self.cleaned_data
            InvitationEvent.objects.create(invitation=invitation, kind="wedding", date=d["wedding_date"],
                                           time=d.get("wedding_time"), venue=d["wedding_venue"],
                                           address=d.get("wedding_address", ""))
            if d.get("engagement_date"):
                InvitationEvent.objects.create(invitation=invitation, kind="engagement", date=d["engagement_date"],
                                               time=d.get("engagement_time"), venue=d["engagement_venue"])
        return invitation


class InvitationEventForm(BSDatesMixin, forms.ModelForm):
    class Meta:
        model = InvitationEvent
        fields = ["kind", "title", "date", "time", "date_bs", "venue", "address", "map_link"]
        widgets = {"date": forms.DateInput(attrs=DATE), "time": forms.TimeInput(attrs=TIME)}


class RSVPForm(forms.ModelForm):
    class Meta:
        model = RSVP
        fields = ["name", "phone", "attending", "guests", "message"]
        labels = {"name": "Your name", "phone": "Phone (optional)", "attending": "Will you join us?",
                  "guests": "Number of guests", "message": "Your wishes for the couple"}
        widgets = {"message": forms.Textarea(attrs={"rows": 3}),
                   "guests": forms.NumberInput(attrs={"min": 1, "max": 20})}

    def clean_guests(self):
        guests = self.cleaned_data["guests"]
        if not 1 <= guests <= 20:
            raise forms.ValidationError("Enter between 1 and 20 guests.")
        return guests


# ---------------- Quotations ----------------
from .models import Quotation, QuotationEvent, QuotationItem  # noqa: E402


class QuotationForm(BSDatesMixin, forms.ModelForm):
    # Asked only when creating; becomes the first event row.
    event_name = forms.CharField(label="First event", max_length=80, required=False, initial="Wedding")
    event_date = forms.DateField(label="Event date", required=False, widget=forms.DateInput(attrs=DATE))
    event_start = forms.TimeField(label="From", required=False, widget=forms.TimeInput(attrs=TIME))
    event_end = forms.TimeField(label="To", required=False, widget=forms.TimeInput(attrs=TIME))
    event_location = forms.CharField(label="Event location", max_length=160, required=False)
    EXTRA = ["event_name", "event_date", "event_start", "event_end", "event_location"]

    class Meta:
        model = Quotation
        fields = ["client_name", "phone", "email", "address", "side", "groom_name", "bride_name", "title",
                  "package", "package_includes", "team", "discount", "advance_percent", "delivery_days",
                  "delivery_date", "delivery_note", "terms", "issued", "valid_until", "status"]
        widgets = {
            "issued": forms.DateInput(attrs=DATE, format="%Y-%m-%d"),
            "valid_until": forms.DateInput(attrs=DATE, format="%Y-%m-%d"),
            "delivery_date": forms.DateInput(attrs=DATE, format="%Y-%m-%d"),
            "package_includes": forms.Textarea(attrs={"rows": 6}),
            "terms": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            for name in self.EXTRA:
                del self.fields[name]

    def clean(self):
        data = super().clean()
        if data.get("event_date") and not data.get("event_location"):
            self.add_error("event_location", "Add where the event is, or clear the event date.")
        if data.get("advance_percent") is not None and data["advance_percent"] > 100:
            self.add_error("advance_percent", "Use a number from 0 to 100.")
        return data

    def save(self, commit=True):
        from django.conf import settings
        creating = self.instance.pk is None
        q = self.instance
        if creating and q.package and not q.package_includes.strip():
            q.package_includes = q.package.includes
        q = super().save(commit=True)
        if creating:
            d = self.cleaned_data
            if d.get("event_date"):
                QuotationEvent.objects.create(quotation=q, name=d.get("event_name") or "Event", date=d["event_date"],
                                              start_time=d.get("event_start"), end_time=d.get("event_end"),
                                              location=d["event_location"])
            if q.package:
                QuotationItem.objects.create(quotation=q, description=f"{q.package.name} package", rate=q.package.price)
            for desc, qty, rate, free in getattr(settings, "QUOTE_DEFAULT_ITEMS", []):
                QuotationItem.objects.create(quotation=q, description=desc, quantity=qty, rate=rate, complimentary=free)
        return q


class QuotationEventForm(BSDatesMixin, forms.ModelForm):
    class Meta:
        model = QuotationEvent
        fields = ["name", "date", "start_time", "end_time", "location", "team"]
        widgets = {"date": forms.DateInput(attrs=DATE), "start_time": forms.TimeInput(attrs=TIME),
                   "end_time": forms.TimeInput(attrs=TIME)}


class QuotationItemForm(forms.ModelForm):
    class Meta:
        model = QuotationItem
        fields = ["description", "quantity", "rate", "complimentary"]


# ---------------- Gallery management ----------------
from .models import GalleryVideo  # noqa: E402


class PhotoEditForm(forms.ModelForm):
    image = forms.ImageField(label="Replace photo", required=False)

    class Meta:
        model = GalleryImage
        fields = ["title", "category", "featured", "image"]


class VideoForm(forms.ModelForm):
    class Meta:
        model = GalleryVideo
        fields = ["title", "category", "youtube_url", "file", "thumbnail"]

    def clean(self):
        data = super().clean()
        has_file = data.get("file") or (self.instance.pk and self.instance.file)
        if not data.get("youtube_url") and not has_file:
            raise forms.ValidationError("Paste a YouTube link or upload an MP4 file.")
        if data.get("youtube_url"):
            probe = GalleryVideo(youtube_url=data["youtube_url"])
            if not probe.youtube_id:
                self.add_error("youtube_url", "That does not look like a YouTube video link.")
        return data

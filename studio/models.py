from django.core.validators import FileExtensionValidator
from django.db import models
from django.utils import timezone

EVENT_TYPES = [
    ("wedding", "Wedding"),
    ("engagement", "Engagement"),
    ("reception", "Reception"),
    ("haldi", "Haldi / Mehendi"),
    ("bratabandha", "Bratabandha"),
    ("pasni", "Pasni"),
    ("birthday", "Birthday / Anniversary"),
    ("live", "Live event coverage"),
    ("drone", "Drone shoot"),
    ("product", "Product photoshoot"),
    ("ad", "Business ad / Reel"),
    ("social", "Social media management"),
    ("website", "Website"),
    ("documentary", "Documentary"),
    ("other", "Other"),
]


class Package(models.Model):
    CATEGORIES = [("event", "Events"), ("business", "Business")]
    category = models.CharField(max_length=10, choices=CATEGORIES, default="event")
    name = models.CharField(max_length=80)
    tagline = models.CharField("Who it is for", max_length=140, blank=True)
    price = models.PositiveIntegerField("Price (Rs)")
    unit = models.CharField("Price note", max_length=40, blank=True, help_text="e.g. full day, per month")
    image = models.ImageField("Cover image", upload_to="packages/", blank=True)
    includes = models.TextField("Package includes", help_text="One item per line.")
    is_active = models.BooleanField("Show on website", default=True)
    order = models.PositiveSmallIntegerField("Position", default=0)

    class Meta:
        ordering = ["category", "order", "price"]

    def __str__(self):
        return self.name

    @property
    def include_list(self):
        return [line.strip() for line in self.includes.splitlines() if line.strip()]


class SiteAsset(models.Model):
    """One uploaded photo or clip per fixed slot on the homepage."""
    SLOTS = [
        ("showreel", "Showreel", "Your showreel video (mp4) or a cover photo for the big frame under the headline. Without it, your newest gallery photo is used."),
        ("gimbal", "Gimbal", "Photo of your gimbal with camera. A PNG with transparent background looks best."),
        ("drone", "Drone", "Photo of your drone, PNG with transparent background. It flies across the Events section."),
        ("light", "Studio light", "Photo of your Godox light, PNG with transparent background, facing right."),
    ]
    slot = models.CharField(max_length=20, unique=True, choices=[(s[0], s[1]) for s in SLOTS])
    file = models.FileField(upload_to="site/", validators=[FileExtensionValidator(
        ["png", "jpg", "jpeg", "webp", "avif", "mp4", "webm"])])

    def __str__(self):
        return self.get_slot_display()

    @property
    def is_video(self):
        return self.file.name.lower().endswith((".mp4", ".webm"))


class GalleryImage(models.Model):
    category = models.CharField(max_length=20, choices=EVENT_TYPES, default="wedding")
    title = models.CharField(max_length=100, blank=True)
    image = models.ImageField(upload_to="gallery/")
    featured = models.BooleanField("Show in homepage gallery", default=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.title or self.get_category_display()


class GalleryVideo(models.Model):
    """A film for the gallery page: a YouTube link (best for long films) or an uploaded MP4 (short clips)."""
    title = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=EVENT_TYPES, default="wedding")
    youtube_url = models.URLField("YouTube link", blank=True)
    file = models.FileField("Or upload an MP4", upload_to="gallery/videos/", blank=True,
                            validators=[FileExtensionValidator(["mp4", "webm", "mov"])])
    thumbnail = models.ImageField("Cover image (optional)", upload_to="gallery/videos/", blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return self.title

    @property
    def youtube_id(self):
        import re
        m = re.search(r"(?:youtu\.be/|v=|embed/|shorts/|live/)([A-Za-z0-9_-]{11})", self.youtube_url or "")
        return m.group(1) if m else ""

    @property
    def embed_url(self):
        return f"https://www.youtube-nocookie.com/embed/{self.youtube_id}?autoplay=1&rel=0" if self.youtube_id else ""

    @property
    def cover_url(self):
        if self.thumbnail:
            return self.thumbnail.url
        return f"https://i.ytimg.com/vi/{self.youtube_id}/hqdefault.jpg" if self.youtube_id else ""


class Booking(models.Model):
    STATUS = [("enquiry", "Enquiry"), ("confirmed", "Confirmed"), ("completed", "Completed"), ("cancelled", "Cancelled")]
    client_name = models.CharField("Booking name", max_length=120)
    email = models.EmailField(blank=True)
    phone = models.CharField("Contact number", max_length=30)
    location = models.CharField("Event location", max_length=200)
    event_name = models.CharField("Name of the event", max_length=160)
    event_type = models.CharField(max_length=20, choices=EVENT_TYPES, default="wedding")
    event_date = models.DateField("Date of the event")
    start_time = models.TimeField("Starts", null=True, blank=True)
    end_time = models.TimeField("Ends", null=True, blank=True)
    package = models.ForeignKey(Package, null=True, blank=True, on_delete=models.SET_NULL)
    total_cost = models.PositiveIntegerField("Total cost (Rs)", default=0)
    advance = models.PositiveIntegerField("Advance received (Rs)", default=0)
    status = models.CharField(max_length=10, choices=STATUS, default="confirmed")
    notes = models.TextField("Private notes", blank=True)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["event_date", "start_time"]

    def __str__(self):
        return f"{self.event_name} ({self.event_date})"

    @property
    def balance(self):
        return self.total_cost - self.advance

    @property
    def bill_no(self):
        return f"RC-{self.event_date.year}-{self.pk:04d}"

    @property
    def holds_date(self):
        return self.status in ("confirmed", "completed")


class Invoice(models.Model):
    """Monthly bill for social media management, ads, websites and other business work."""
    client_name = models.CharField("Contact person", max_length=120)
    business_name = models.CharField(max_length=160)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.CharField(max_length=200, blank=True)
    issued = models.DateField("Bill date", default=timezone.localdate)
    period_start = models.DateField("Service period from", null=True, blank=True)
    period_end = models.DateField("Service period to", null=True, blank=True)
    discount = models.PositiveIntegerField("Discount (Rs)", default=0)
    paid = models.PositiveIntegerField("Amount received (Rs)", default=0)
    notes = models.TextField("Note printed on the bill", blank=True)

    class Meta:
        ordering = ["-issued", "-id"]

    def __str__(self):
        return f"{self.number} {self.business_name}"

    @property
    def number(self):
        return f"SM-{self.issued.year}-{self.pk:04d}"

    @property
    def subtotal(self):
        return sum(i.amount for i in self.items.all())

    @property
    def total(self):
        return max(self.subtotal - self.discount, 0)

    @property
    def balance(self):
        return self.total - self.paid


class InvoiceItem(models.Model):
    invoice = models.ForeignKey(Invoice, related_name="items", on_delete=models.CASCADE)
    description = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    rate = models.PositiveIntegerField("Rate (Rs)")

    class Meta:
        ordering = ["id"]

    @property
    def amount(self):
        return self.quantity * self.rate


# ---------------- Wedding invitations ----------------

INVITE_THEMES = [("sindoor", "Sindoor red and gold"), ("emerald", "Emerald and gold"), ("marigold", "Marigold and ivory")]
INVITE_LANGS = [("ne", "Nepali"), ("hi", "Hindi")]
INVITE_EVENT_KINDS = [
    ("engagement", "Engagement"), ("tilak", "Sagun / Tilak"), ("mehendi", "Mehendi"), ("haldi", "Haldi"),
    ("sangeet", "Sangeet"), ("janti", "Janti / Baraat"), ("wedding", "Wedding"), ("reception", "Reception"),
    ("other", "Other"),
]
RESERVED_SLUGS = {"studio", "admin", "p", "static", "media", "gallery"}


class Invitation(models.Model):
    groom_name = models.CharField("Groom's name (English)", max_length=60)
    bride_name = models.CharField("Bride's name (English)", max_length=60)
    groom_name_np = models.CharField("Groom's name (Devanagari)", max_length=60, blank=True)
    bride_name_np = models.CharField("Bride's name (Devanagari)", max_length=60, blank=True)
    slug = models.SlugField("Web address", max_length=120, unique=True, blank=True,
                            help_text="Leave empty to make it automatically, e.g. ram-weds-sita")
    language = models.CharField("Card language", max_length=2, choices=INVITE_LANGS, default="ne")
    theme = models.CharField(max_length=10, choices=INVITE_THEMES, default="sindoor")
    groom_parents = models.CharField("Groom's parents", max_length=160, blank=True,
                                     help_text="e.g. Son of Mr. Hari Prasad Sharma & Mrs. Gita Sharma")
    bride_parents = models.CharField("Bride's parents", max_length=160, blank=True)
    cover_photo = models.ImageField("Couple photo (cover)", upload_to="invites/", blank=True)
    groom_photo = models.ImageField("Groom's photo", upload_to="invites/", blank=True)
    bride_photo = models.ImageField("Bride's photo", upload_to="invites/", blank=True)
    message_np = models.TextField("Invitation message (Nepali / Hindi)", blank=True,
                                  help_text="Leave empty to use the traditional wording.")
    message_en = models.TextField("Invitation message (English)", blank=True)
    music = models.FileField("Background music", upload_to="invites/music/", blank=True,
                             validators=[FileExtensionValidator(["mp3", "m4a", "aac", "ogg"])],
                             help_text="MP3 works on every phone. Use a song you have the right to use.")
    family_phone = models.CharField("Family contact number", max_length=40, blank=True)
    rsvp_open = models.BooleanField("Guests can confirm attendance", default=True)
    is_live = models.BooleanField("Published", default=True, help_text="Unpublished cards are visible only to you.")
    booking = models.ForeignKey("Booking", null=True, blank=True, on_delete=models.SET_NULL)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]

    def __str__(self):
        return f"{self.groom_name} weds {self.bride_name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            from django.utils.text import slugify
            base = slugify(f"{self.groom_name} weds {self.bride_name}") or "wedding"
            slug, n = base, 2
            while Invitation.objects.filter(slug=slug).exclude(pk=self.pk).exists() or slug in RESERVED_SLUGS:
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse("invite", args=[self.slug])

    @property
    def main_event(self):
        events = list(self.events.all())
        return next((e for e in events if e.kind == "wedding"), events[0] if events else None)


class InvitationEvent(models.Model):
    invitation = models.ForeignKey(Invitation, related_name="events", on_delete=models.CASCADE)
    kind = models.CharField("Ceremony", max_length=12, choices=INVITE_EVENT_KINDS, default="wedding")
    title = models.CharField("Custom name", max_length=60, blank=True, help_text="Only if 'Other'")
    date = models.DateField()
    time = models.TimeField(null=True, blank=True)
    date_bs = models.CharField("Date in B.S.", max_length=60, blank=True, help_text="e.g. २०८३ मंसिर १२, शुक्रबार")
    venue = models.CharField(max_length=120)
    address = models.CharField(max_length=200, blank=True)
    map_link = models.URLField("Google Maps link", blank=True)

    class Meta:
        ordering = ["date", "time"]

    def __str__(self):
        return f"{self.get_kind_display()} {self.date}"

    def starts(self):
        import datetime
        return datetime.datetime.combine(self.date, self.time or datetime.time(10, 0))

    @property
    def maps_url(self):
        from urllib.parse import quote_plus
        return self.map_link or "https://www.google.com/maps/search/?api=1&query=" + quote_plus(f"{self.venue} {self.address}")

    def calendar_url(self, invitation):
        import datetime
        from urllib.parse import urlencode
        start = self.starts()
        end = start + datetime.timedelta(hours=4)
        name = self.title or self.get_kind_display()
        return "https://calendar.google.com/calendar/render?" + urlencode({
            "action": "TEMPLATE", "text": f"{name}: {invitation}",
            "dates": f"{start:%Y%m%dT%H%M%S}/{end:%Y%m%dT%H%M%S}", "ctz": "Asia/Kathmandu",
            "location": f"{self.venue}, {self.address}".strip(", ")})


class InvitationPhoto(models.Model):
    invitation = models.ForeignKey(Invitation, related_name="photos", on_delete=models.CASCADE)
    image = models.ImageField(upload_to="invites/gallery/")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created"]


class RSVP(models.Model):
    ANSWERS = [("yes", "Attending"), ("maybe", "Maybe"), ("no", "Cannot attend")]
    invitation = models.ForeignKey(Invitation, related_name="rsvps", on_delete=models.CASCADE)
    name = models.CharField(max_length=80)
    phone = models.CharField(max_length=30, blank=True)
    attending = models.CharField(max_length=5, choices=ANSWERS, default="yes")
    guests = models.PositiveSmallIntegerField(default=1)
    message = models.TextField(blank=True, max_length=500)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created"]


# ---------------- Quotations ----------------

QUOTE_TERMS = (
    "20% of the total is needed as advance to confirm the booking.\n"
    "Full delivery (edited photos, films and album) within 28 days of the last event.\n"
    "Other details will be added shortly."
)


class Quotation(models.Model):
    SIDES = [("bride", "Bride side"), ("groom", "Groom side"), ("both", "Both sides"), ("na", "Not a wedding")]
    STATUS = [("draft", "Draft"), ("sent", "Sent"), ("accepted", "Accepted"), ("declined", "Declined")]

    client_name = models.CharField("Client name", max_length=120)
    phone = models.CharField("Contact number", max_length=30)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=200, blank=True)
    side = models.CharField("Bride / groom side", max_length=5, choices=SIDES, default="bride")
    bride_name = models.CharField(max_length=80, blank=True)
    groom_name = models.CharField(max_length=80, blank=True)
    title = models.CharField("Quotation for", max_length=160, default="Wedding photography & cinematography")
    package = models.ForeignKey(Package, null=True, blank=True, on_delete=models.SET_NULL)
    package_includes = models.TextField("Package includes", blank=True, help_text="One item per line.")
    team = models.CharField("Team / cameramen", max_length=200, blank=True,
                            help_text="e.g. 2 photographers, 2 videographers, 1 drone operator")
    discount = models.PositiveIntegerField("Discount (Rs)", default=0)
    advance_percent = models.PositiveSmallIntegerField("Advance needed (%)", default=20)
    delivery_days = models.PositiveSmallIntegerField("Delivery within (days)", default=28)
    delivery_date = models.DateField("Delivery date", null=True, blank=True,
                                     help_text="Leave empty to count the days from the last event.")
    delivery_note = models.CharField("What is delivered", max_length=200,
                                     default="Full delivery: edited photos, cinematic film, highlight reel and album")
    terms = models.TextField("Notes & terms", default=QUOTE_TERMS)
    issued = models.DateField("Quotation date", default=timezone.localdate)
    valid_until = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default="draft")
    booking = models.ForeignKey("Booking", null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-issued", "-id"]

    def __str__(self):
        return f"{self.number} {self.client_name}"

    @property
    def number(self):
        return f"QT-{self.issued.year}-{self.pk:04d}"

    @property
    def couple(self):
        return " & ".join(n for n in (self.groom_name, self.bride_name) if n)

    @property
    def subtotal(self):
        return sum(i.amount for i in self.items.all())

    @property
    def total(self):
        return max(self.subtotal - self.discount, 0)

    @property
    def advance_amount(self):
        return round(self.total * self.advance_percent / 100)

    @property
    def balance(self):
        return self.total - self.advance_amount

    @property
    def include_list(self):
        return [line.strip() for line in self.package_includes.splitlines() if line.strip()]

    @property
    def term_list(self):
        return [line.strip() for line in self.terms.splitlines() if line.strip()]

    @property
    def last_event_date(self):
        dates = [e.date for e in self.events.all()]
        return max(dates) if dates else None

    @property
    def delivery_by(self):
        import datetime
        if self.delivery_date:
            return self.delivery_date
        last = self.last_event_date
        return last + datetime.timedelta(days=self.delivery_days) if last else None


class QuotationEvent(models.Model):
    quotation = models.ForeignKey(Quotation, related_name="events", on_delete=models.CASCADE)
    name = models.CharField("Event", max_length=80)
    date = models.DateField()
    start_time = models.TimeField("From", null=True, blank=True)
    end_time = models.TimeField("To", null=True, blank=True)
    location = models.CharField(max_length=160)
    team = models.CharField("Team for this event", max_length=160, blank=True)

    class Meta:
        ordering = ["date", "start_time", "id"]

    @property
    def times(self):
        parts = [t.strftime("%I:%M %p").lstrip("0") for t in (self.start_time, self.end_time) if t]
        return " – ".join(parts)


class QuotationItem(models.Model):
    quotation = models.ForeignKey(Quotation, related_name="items", on_delete=models.CASCADE)
    description = models.CharField(max_length=200)
    quantity = models.PositiveIntegerField(default=1)
    rate = models.PositiveIntegerField("Rate (Rs)", default=0)
    complimentary = models.BooleanField("Complimentary (free)", default=False)

    class Meta:
        ordering = ["id"]

    @property
    def amount(self):
        return 0 if self.complimentary else self.quantity * self.rate


class DayStatus(models.Model):
    """A date the studio marked by hand in Studio → Availability. It wins over what bookings say."""
    FULL, LIMITED, RESERVED, PENDING, FREE = "full", "limited", "reserved", "pending", "free"
    STATUS = [(FULL, "Booked"), (LIMITED, "Partly booked (can take more)"), (RESERVED, "Reserved"),
              (PENDING, "Pending"), (FREE, "Available")]
    date = models.DateField(unique=True)
    status = models.CharField(max_length=10, choices=STATUS)
    note = models.CharField(max_length=120, blank=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date"]
        verbose_name_plural = "day statuses"

    def __str__(self):
        return f"{self.date}: {self.get_status_display()}"

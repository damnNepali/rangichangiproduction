from django.contrib.auth import views as auth
from django.urls import path

from . import views_dash as d
from . import views_gallery as g
from . import views_invite as w
from . import views_public as p
from . import views_quote as q

urlpatterns = [
    # Public website
    path("", p.home, name="home"),
    path("p/packages/<str:category>/", p.packages_partial, name="packages_partial"),
    path("p/calendar/", p.calendar_partial, name="calendar_partial"),
    path("p/day/", p.day_partial, name="day_partial"),
    path("p/enquiry/", p.enquiry, name="enquiry"),
    path("gallery/", g.gallery_page, name="gallery"),
    path("p/gallery/", p.gallery_partial, name="gallery_partial"),
    path("p/bs/", p.bs_to_ad, name="bs_to_ad"),
    path("robots.txt", p.robots, name="robots"),
    path("sitemap.xml", p.sitemap, name="sitemap"),

    # Studio dashboard (login required)
    path("studio/login/", auth.LoginView.as_view(template_name="dash/login.html", redirect_authenticated_user=True), name="login"),
    path("studio/logout/", auth.LogoutView.as_view(), name="logout"),
    path("studio/", d.overview, name="overview"),
    path("studio/calendar/", d.calendar_partial, name="dash_calendar"),

    path("studio/availability/", d.availability, name="availability"),
    path("studio/availability/set/", d.availability_set, name="availability_set"),

    path("studio/bookings/", d.bookings, name="bookings"),
    path("studio/bookings/new/", d.booking_edit, name="booking_new"),
    path("studio/bookings/conflict/", d.booking_conflict, name="booking_conflict"),
    path("studio/bookings/<int:pk>/edit/", d.booking_edit, name="booking_edit"),
    path("studio/bookings/<int:pk>/delete/", d.booking_delete, name="booking_delete"),
    path("studio/bookings/<int:pk>/status/<str:status>/", d.booking_status, name="booking_status"),
    path("studio/bookings/<int:pk>/bill/", d.booking_bill, name="booking_bill"),

    path("studio/invoices/", d.invoices, name="invoices"),
    path("studio/invoices/new/", d.invoice_edit, name="invoice_new"),
    path("studio/invoices/<int:pk>/", d.invoice_detail, name="invoice_detail"),
    path("studio/invoices/<int:pk>/edit/", d.invoice_edit, name="invoice_edit"),
    path("studio/invoices/<int:pk>/delete/", d.invoice_delete, name="invoice_delete"),
    path("studio/invoices/<int:pk>/items/add/", d.item_add, name="item_add"),
    path("studio/invoices/items/<int:pk>/delete/", d.item_delete, name="item_delete"),
    path("studio/invoices/<int:pk>/bill/", d.invoice_bill, name="invoice_bill"),

    path("studio/packages/", d.packages, name="packages"),
    path("studio/packages/new/", d.package_edit, name="package_new"),
    path("studio/packages/<int:pk>/edit/", d.package_edit, name="package_edit"),
    path("studio/packages/<int:pk>/delete/", d.package_delete, name="package_delete"),

    path("studio/media/", d.media, name="media"),
    path("studio/media/slot/<str:slot>/", d.asset_upload, name="asset_upload"),
    path("studio/media/slot/<str:slot>/clear/", d.asset_clear, name="asset_clear"),
    path("studio/media/gallery/add/", d.gallery_add, name="gallery_add"),
    path("studio/media/gallery/<int:pk>/delete/", d.gallery_delete, name="gallery_delete"),

    path("studio/gallery/", g.manage, name="gallery_manage"),
    path("studio/gallery/photo/<int:pk>/", g.photo_edit, name="photo_edit"),
    path("studio/gallery/photos/delete/", g.photos_bulk_delete, name="photos_bulk_delete"),
    path("studio/gallery/videos/add/", g.video_add, name="video_add"),
    path("studio/gallery/videos/<int:pk>/edit/", g.video_edit, name="video_edit"),
    path("studio/gallery/videos/<int:pk>/delete/", g.video_delete, name="video_delete"),

    path("studio/invitations/", w.invites, name="invites"),
    path("studio/invitations/new/", w.invite_edit, name="invite_new"),
    path("studio/invitations/<int:pk>/", w.invite_detail, name="invite_detail"),
    path("studio/invitations/<int:pk>/edit/", w.invite_edit, name="invite_edit"),
    path("studio/invitations/<int:pk>/delete/", w.invite_delete, name="invite_delete"),
    path("studio/invitations/<int:pk>/events/add/", w.invite_event_add, name="invite_event_add"),
    path("studio/invitations/events/<int:pk>/delete/", w.invite_event_delete, name="invite_event_delete"),
    path("studio/invitations/<int:pk>/photos/add/", w.invite_photos_add, name="invite_photos_add"),
    path("studio/invitations/photos/<int:pk>/delete/", w.invite_photo_delete, name="invite_photo_delete"),
    path("studio/invitations/rsvp/<int:pk>/delete/", w.rsvp_delete, name="rsvp_delete"),

    path("studio/quotations/", q.quotes, name="quotes"),
    path("studio/quotations/new/", q.quote_edit, name="quote_new"),
    path("studio/quotations/<int:pk>/", q.quote_detail, name="quote_detail"),
    path("studio/quotations/<int:pk>/edit/", q.quote_edit, name="quote_edit"),
    path("studio/quotations/<int:pk>/delete/", q.quote_delete, name="quote_delete"),
    path("studio/quotations/<int:pk>/pdf/", q.quote_pdf, name="quote_pdf"),
    path("studio/quotations/<int:pk>/status/<str:status>/", q.quote_status, name="quote_status"),
    path("studio/quotations/<int:pk>/booking/", q.quote_to_booking, name="quote_to_booking"),
    path("studio/quotations/<int:pk>/events/add/", q.quote_event_add, name="quote_event_add"),
    path("studio/quotations/events/<int:pk>/delete/", q.quote_event_delete, name="quote_event_delete"),
    path("studio/quotations/<int:pk>/items/add/", q.quote_item_add, name="quote_item_add"),
    path("studio/quotations/items/<int:pk>/delete/", q.quote_item_delete, name="quote_item_delete"),
    path("studio/quotations/items/<int:pk>/edit/", q.quote_item_edit, name="quote_item_edit"),
    path("studio/quotations/events/<int:pk>/edit/", q.quote_event_edit, name="quote_event_edit"),
    path("studio/quotations/<int:pk>/part/<str:which>/", q.quote_part, name="quote_part"),

    # Wedding cards live at the top level, e.g. /ram-weds-sita/. Keep these last.
    path("<slug:slug>/rsvp/", w.rsvp, name="invite_rsvp"),
    path("<slug:slug>/", w.invite, name="invite"),
]

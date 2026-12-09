from django import forms as f
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.templatetags.static import static
from django.views.decorators.http import require_POST

from .forms import GalleryForm, PhotoEditForm, VideoForm
from .models import EVENT_TYPES, GalleryImage, GalleryVideo


# ---------- Public gallery page: /gallery/ ----------

# Shown until photos are uploaded in Studio → Gallery. Files live in static/img/home/.
STARTER_PHOTOS = [
    ("hero-1", "wedding", "Wedding smiles"), ("g04", "prewedding", "Golden hour"), ("svc-haldi", "haldi", "Haldi colours"),
    ("g09", "wedding", "Varmala"), ("g02", "prewedding", "Forehead kiss"), ("svc-pasni", "pasni", "First rice"),
    ("hero-2", "wedding", "The bride"), ("g07", "haldi", "Haldi splash"), ("svc-reception", "reception", "Reception"),
    ("g01", "wedding", "Bride entry"), ("g10", "prewedding", "In the woods"), ("g14", "pasni", "Pasni blessings"),
    ("svc-wedding", "wedding", "Wedding stage"), ("g03", "prewedding", "Hearts"), ("g17", "haldi", "Haldi laughter"),
    ("hero-3", "wedding", "Garlands"), ("g16", "reception", "Arrival"), ("g06", "prewedding", "Close"),
    ("g05", "wedding", "Tika"), ("hero-4", "haldi", "Mehendi day"), ("g08", "prewedding", "Garden walk"),
    ("g12", "wedding", "Hands and garlands"), ("story-1", "prewedding", "Embrace"), ("g13", "wedding", "Bride joy"),
    ("g11", "prewedding", "Rainy day"), ("g18", "prewedding", "The proposal"), ("hero-5", "wedding", "Together"),
    ("svc-prewedding", "prewedding", "Forehead touch"), ("g19", "wedding", "Varmala moment"), ("story-3", "prewedding", "Twirl"),
    ("svc-engagement", "engagement", "Hands held"), ("g20", "prewedding", "Portrait"), ("story-2", "engagement", "Rings"),
    ("g15", "other", "Portrait"), ("cta", "wedding", "Laughter"),
    ("ig/p-dtssoiwdido", "bratabandha", "Bratabandha"), ("ig/p-drv36ezau4-", "corporate", "Seminar"),
    ("ig/p-dszrmxrabld", "corporate", "Cultural night"), ("ig/reel-dvjabwkdgkp", "corporate", "Brand shoot, behind the scenes"),
    ("ig/p-dydwxwmgx6q", "wedding", "Heritage bride"), ("ig/p-dxhaddpgtby", "pasni", "Pasni family"),
    ("ig/p-dx8s5q6guxg", "prewedding", "By the pond"), ("ig/p-dwucpzudhwb", "wedding", "Bridal portrait"),
    ("ig/p-drmc15sjpdf", "wedding", "Couple portrait"), ("ig/p-drmchzpjfqn", "wedding", "The bride"),
    ("ig/p-drmehhbdg3v", "reception", "Groom portrait"), ("ig/p-drnbfoeazee", "reception", "Reception look"),
    ("ig/p-dv5vwv2afew", "wedding", "Bride in red"), ("ig/p-dv5nkcugeqm", "haldi", "Haldi sisters"),
    ("ig/p-dubuvhmas3p", "pasni", "Pasni"), ("ig/p-dsrfdycashj", "engagement", "The proposal"),
    ("ig/p-dtf96txgf7r", "wedding", "Together"), ("ig/p-dvqevtwgwcm", "other", "Little guest"),
    ("ig/p-drm4fd6jaaw", "other", "Studio portrait"), ("ig/p-dvo1blme8hw", "wedding", "Stairway"),
    ("ig/p-dsh-oioe-1r", "wedding", "Ceremony"),
]
STARTER_LABELS = {"wedding": "Wedding", "prewedding": "Pre-wedding", "haldi": "Haldi & Mehendi", "pasni": "Pasni",
                  "reception": "Reception", "engagement": "Engagement", "bratabandha": "Bratabandha",
                  "corporate": "Corporate & events", "other": "Portraits"}


def _starter():
    photos = [{"url": static(f"img/{f if '/' in f else 'home/' + f}.webp"), "title": t, "label": STARTER_LABELS[c], "cat": c}
              for f, c, t in STARTER_PHOTOS]
    cats = list(dict.fromkeys((p["cat"], p["label"]) for p in photos))
    return photos, cats


def gallery_page(request):
    tab = "videos" if request.GET.get("tab") == "videos" else "photos"
    photos = GalleryImage.objects.all()
    used = dict(EVENT_TYPES)
    photo_cats = [(k, used[k]) for k in dict.fromkeys(photos.values_list("category", flat=True))]
    videos = GalleryVideo.objects.all()
    first = [{"url": g.image.url, "title": g.title or g.get_category_display(), "label": g.get_category_display(), "cat": g.category}
             for g in photos[:24]]
    starter = not first
    if starter:
        first, photo_cats = _starter()
    return render(request, "public/gallery.html", {
        "tab": tab, "photos": first, "more": not starter and photos.count() > 24, "next_page": 2, "cat": "",
        "cats": photo_cats, "videos": videos, "photo_count": len(first) if starter else photos.count(),
        "video_count": videos.count() or 1, "starter": starter, "head_img": first[0]["url"]})


# ---------- Studio: manage photos and videos ----------

@login_required
def manage(request):
    cat = request.GET.get("cat", "")
    qs = GalleryImage.objects.all()
    if cat:
        qs = qs.filter(category=cat)
    page = Paginator(qs, 48).get_page(request.GET.get("page"))
    return render(request, "dash/gallery.html", {
        "nav": "gallery", "page": page, "cat": cat, "cats": EVENT_TYPES, "gallery_form": GalleryForm(),
        "video_form": VideoForm(), "videos": GalleryVideo.objects.all(), "total": GalleryImage.objects.count()})


@login_required
def photo_edit(request, pk):
    """HTMX: swap a photo card for an edit form, save it, and swap the card back."""
    photo = get_object_or_404(GalleryImage, pk=pk)
    if request.GET.get("cancel"):
        return render(request, "dash/_photo_card.html", {"g": photo})
    form = PhotoEditForm(request.POST or None, request.FILES or None, instance=photo, prefix=f"p{pk}")
    if request.method == "POST" and form.is_valid():
        form.save()
        return render(request, "dash/_photo_card.html", {"g": photo, "saved": True})
    return render(request, "dash/_photo_edit.html", {"g": photo, "form": form})


@login_required
@require_POST
def photos_bulk_delete(request):
    ids = [int(i) for i in request.POST.getlist("ids") if i.isdigit()]
    n = GalleryImage.objects.filter(pk__in=ids).count()
    for g in GalleryImage.objects.filter(pk__in=ids):
        g.image.delete(save=False)
        g.delete()
    messages.success(request, f"{n} photo{'s' if n != 1 else ''} deleted.")
    return redirect("gallery_manage")


@login_required
@require_POST
def video_add(request):
    form = VideoForm(request.POST, request.FILES)
    if form.is_valid():
        form.save()
        messages.success(request, "Video added to the gallery.")
    else:
        messages.error(request, " ".join(e for errs in form.errors.values() for e in errs))
    return redirect("/studio/gallery/#videos")


@login_required
def video_edit(request, pk):
    video = get_object_or_404(GalleryVideo, pk=pk)
    form = VideoForm(request.POST or None, request.FILES or None, instance=video)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Video updated.")
        return redirect("/studio/gallery/#videos")
    return render(request, "dash/form.html", {"nav": "gallery", "form": form, "title": f"Edit video: {video.title}",
                                              "cancel": "gallery_manage"})


@login_required
@require_POST
def video_delete(request, pk):
    video = get_object_or_404(GalleryVideo, pk=pk)
    if video.file:
        video.file.delete(save=False)
    if video.thumbnail:
        video.thumbnail.delete(save=False)
    video.delete()
    return HttpResponse("")

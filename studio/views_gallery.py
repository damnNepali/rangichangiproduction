from django import forms as f
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import GalleryForm, PhotoEditForm, VideoForm
from .models import EVENT_TYPES, GalleryImage, GalleryVideo


# ---------- Public gallery page: /gallery/ ----------

def gallery_page(request):
    tab = "videos" if request.GET.get("tab") == "videos" else "photos"
    photos = GalleryImage.objects.all()
    used = dict(EVENT_TYPES)
    photo_cats = [(k, used[k]) for k in dict.fromkeys(photos.values_list("category", flat=True))]
    videos = GalleryVideo.objects.all()
    first = [{"url": g.image.url, "title": g.title or g.get_category_display(), "label": g.get_category_display()}
             for g in photos[:24]]
    return render(request, "public/gallery.html", {
        "tab": tab, "photos": first, "more": photos.count() > 24, "next_page": 2, "cat": "",
        "cats": photo_cats, "videos": videos, "photo_count": photos.count(), "video_count": videos.count()})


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

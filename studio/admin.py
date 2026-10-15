from django.contrib import admin

from .models import Booking, GalleryImage, Invoice, InvoiceItem, Package, SiteAsset

admin.site.register([Package, SiteAsset, GalleryImage, Booking])


class ItemInline(admin.TabularInline):
    model = InvoiceItem
    extra = 1


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    inlines = [ItemInline]

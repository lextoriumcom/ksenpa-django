from django.contrib import admin
import nested_admin

from .models import (
    SiteSettings,
    HeroFact,
    Method,
    Tariff,
    TariffFeature,
    GallerySlide,
    SocialLink,
    Lead,
)


class HeroFactInline(nested_admin.NestedTabularInline):
    model = HeroFact
    extra = 0


class MethodInline(nested_admin.NestedStackedInline):
    model = Method
    extra = 0


class TariffFeatureInline(nested_admin.NestedTabularInline):
    model = TariffFeature
    extra = 0


class TariffInline(nested_admin.NestedStackedInline):
    model = Tariff
    extra = 0
    inlines = [TariffFeatureInline]


class GallerySlideInline(nested_admin.NestedTabularInline):
    model = GallerySlide
    extra = 0


class SocialLinkInline(nested_admin.NestedTabularInline):
    model = SocialLink
    extra = 0


@admin.register(SiteSettings)
class SiteSettingsAdmin(nested_admin.NestedModelAdmin):
    inlines = [
        HeroFactInline,
        MethodInline,
        TariffInline,
        GallerySlideInline,
        SocialLinkInline,
    ]

    def has_add_permission(self, request):
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Lead)
class LeadAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'phone', 'tariff', 'created_at')
    list_filter = ('tariff', 'created_at')
    search_fields = ('name', 'email', 'phone')
    readonly_fields = ('name', 'email', 'phone', 'tariff', 'created_at')

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

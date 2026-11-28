from django.contrib import admin

import nested_admin

from .models import (
    AboutSettings,
    ContactSettings,
    FooterSettings,
    GallerySettings,
    GallerySlide,
    HeroFact,
    HeroSettings,
    Lead,
    Method,
    MethodsSettings,
    PricingSettings,
    SocialLink,
    SocialSettings,
    Tariff,
    TariffFeature,
)


class SingletonAdminMixin:
    """Одна запись: запрещаем добавление и удаление."""

    def has_add_permission(self, request):
        return not self.model.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


# --- Первый экран ---
class HeroFactInline(admin.TabularInline):
    model = HeroFact
    extra = 0


@admin.register(HeroSettings)
class HeroSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    inlines = [HeroFactInline]


# --- Обо мне ---
@admin.register(AboutSettings)
class AboutSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    pass


# --- Методики ---
class MethodInline(admin.StackedInline):
    model = Method
    extra = 0


@admin.register(MethodsSettings)
class MethodsSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    inlines = [MethodInline]


# --- Тарифы ---
class TariffFeatureInline(nested_admin.NestedTabularInline):
    model = TariffFeature
    extra = 0


class TariffInline(nested_admin.NestedStackedInline):
    model = Tariff
    extra = 0
    inlines = [TariffFeatureInline]


@admin.register(PricingSettings)
class PricingSettingsAdmin(SingletonAdminMixin, nested_admin.NestedModelAdmin):
    inlines = [TariffInline]


# --- Форма и заявки ---
@admin.register(ContactSettings)
class ContactSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    fieldsets = (
        ('Форма', {'fields': ('title', 'image')}),
        (
            'Отправка заявки',
            {
                'fields': (
                    'recipient_email',
                    'manager_email_subject',
                    'manager_email_body',
                    'send_client_email',
                    'client_email_subject',
                    'client_email_body',
                )
            },
        ),
    )


# --- Галерея ---
class GallerySlideInline(admin.TabularInline):
    model = GallerySlide
    extra = 0


@admin.register(GallerySettings)
class GallerySettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    inlines = [GallerySlideInline]


# --- Соцсети ---
class SocialLinkInline(admin.TabularInline):
    model = SocialLink
    extra = 0


@admin.register(SocialSettings)
class SocialSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    inlines = [SocialLinkInline]


# --- Подвал ---
@admin.register(FooterSettings)
class FooterSettingsAdmin(SingletonAdminMixin, admin.ModelAdmin):
    pass


# --- Заявки ---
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

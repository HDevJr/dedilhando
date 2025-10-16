from django.contrib import admin
from .models import AdSpot


@admin.register(AdSpot)
class AdSpotAdmin(admin.ModelAdmin):
    list_display = ("title", "position", "active", "created_at")
    list_filter = ("position", "active")
    search_fields = ("title",)

    fieldsets = (
        (None, {
            "fields": ("title", "position", "active")
        }),
        ("Imagem + Link", {
            "fields": ("image", "link_url"),
            "description": "Use esta opção para anúncios simples enviados pelo anunciante."
        }),
        ("HTML Completo", {
            "fields": ("html",),
            "description": "Use esta opção se o anunciante enviar código HTML pronto (ex: AdSense)."
        }),
    )

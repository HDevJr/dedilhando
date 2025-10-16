from django.db import models


class AdSpot(models.Model):
    POSITION_CHOICES = [
        ("rail_left", "Lateral Esquerda"),
        ("rail_right", "Lateral Direita"),
        ("footer", "Rodapé"),
    ]

    title = models.CharField("Nome do anúncio", max_length=100, default="Anúncio")
    position = models.CharField(
        "Posição", max_length=20, choices=POSITION_CHOICES, default="footer"
    )

    # --- opção 1: imagem + link
    image = models.ImageField("Imagem (opcional)", upload_to="ads/", blank=True, null=True)
    link_url = models.URLField("Link do anúncio", blank=True)

    # --- opção 2: HTML puro (ex: snippet do AdSense)
    html = models.TextField("Código HTML (opcional)", blank=True)

    active = models.BooleanField("Ativo", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Anúncio"
        verbose_name_plural = "Anúncios"

    def __str__(self):
        return f"{self.title} ({self.get_position_display()})"

    def has_html(self):
        return bool(self.html.strip())

    def has_image(self):
        return bool(self.image and self.link_url)

from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Order(models.Model):
    STATUS_CHOICES = [
        ("PENDING", "Pendente"),
        ("PAID", "Pago"),
        ("EXPIRED", "Expirado"),
        ("CANCELED", "Cancelado"),
    ]
    user = models.ForeignKey(User, null=True, blank=True, on_delete=models.SET_NULL)
    amount_cents = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="PENDING")
    provider = models.CharField(max_length=20, default="mp")
    provider_payment_id = models.CharField(max_length=64, blank=True)
    pix_qr_base64 = models.TextField(blank=True)
    pix_payload = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.pk} {self.status}"

from django.conf import settings
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.generic import TemplateView
from django.utils.decorators import method_decorator
from django.views.decorators.clickjacking import xframe_options_sameorigin
from datetime import timedelta
import os, json, mercadopago
from .models import Order


@method_decorator(xframe_options_sameorigin, name="dispatch")
class CheckoutView(TemplateView):
    template_name = "checkout.html"

@csrf_exempt
def create_order(request):
    if request.method != "POST":
        return HttpResponseBadRequest("Use POST")

    if not getattr(settings, "MP_ACCESS_TOKEN", None):
        return JsonResponse({"error": "MP_ACCESS_TOKEN não configurado no settings."}, status=500)

    try:
        data = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "JSON inválido"}, status=400)

    method = data.get("method")
    amount_cents = int(data.get("amount_cents") or 0)

    if method != "pix":
        return JsonResponse({"error": "only pix in MVP"}, status=400)
    if amount_cents <= 0:
        return JsonResponse({"error": "invalid amount"}, status=400)

    order = Order.objects.create(
        user=request.user if request.user.is_authenticated else None,
        amount_cents=amount_cents,
        status="PENDING",
        provider="mp",
    )

    sdk = mercadopago.SDK(settings.MP_ACCESS_TOKEN)
    amount_brl = round(amount_cents / 100, 2)

    payload = {
        "transaction_amount": amount_brl,
        "description": f"Pedido #{order.pk} - PDF Aulas",
        "payment_method_id": "pix",
        "payer": {
            "email": (getattr(order.user, "email", None) or "comprador@teste.com")
        },
        "date_of_expiration": (timezone.now() + timedelta(
            minutes=getattr(settings, "PIX_EXPIRATION_MINUTES", 30)
        )).isoformat(),
    }

    notification_url = getattr(settings, "MP_NOTIFICATION_URL", "")
    if notification_url:
        payload["notification_url"] = notification_url

    result = sdk.payment().create(payload)
    if result.get("status") not in (200, 201):
        return JsonResponse({"error": "mp_error", "detail": result}, status=400)

    mp_payment = result["response"]
    order.provider_payment_id = str(mp_payment["id"])

    td = (mp_payment.get("point_of_interaction", {}) or {}).get("transaction_data", {}) or {}
    order.pix_payload = td.get("qr_code", "")
    order.pix_qr_base64 = td.get("qr_code_base64", "")
    order.save()

    pix_qr_dataurl = f"data:image/png;base64,{order.pix_qr_base64}" if order.pix_qr_base64 else ""

    return JsonResponse({
        "order_id": order.pk,
        "status": order.status,
        "pix_payload": order.pix_payload,
        "pix_qr_base64": order.pix_qr_base64,
        "pix_qr_dataurl": pix_qr_dataurl,
    })

def order_status(request, pk: int):
    """
    Se estiver PENDING, tenta consultar no MP e atualizar o status.
    Isso permite que o polling no frontend funcione mesmo sem webhook em dev.
    """
    if not getattr(settings, "MP_ACCESS_TOKEN", None):
        return JsonResponse({"error": "MP_ACCESS_TOKEN não configurado"}, status=500)

    order = get_object_or_404(Order, pk=pk)

    if order.provider == "mp" and order.status == "PENDING" and order.provider_payment_id:
        try:
            sdk = mercadopago.SDK(settings.MP_ACCESS_TOKEN)
            res = sdk.payment().get(order.provider_payment_id)
            if res.get("status") == 200:
                p = res["response"]
                st = p.get("status")
                if st == "approved":
                    order.status = "PAID"
                    order.save()
                elif st in ("cancelled", "rejected", "refunded", "charged_back"):
                    order.status = "CANCELED"
                    order.save()
        except Exception:
            pass

    return JsonResponse({"order_id": pk, "status": order.status})


@csrf_exempt
def mp_webhook(request):
    """
    Webhook do Mercado Pago. Configure a URL pública no dashboard/MP_NOTIFICATION_URL.
    """
    if request.method != "POST":
        return HttpResponseBadRequest("Use POST")

    if not getattr(settings, "MP_ACCESS_TOKEN", None):
        return HttpResponse(status=200)

    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return HttpResponse(status=200)

    mp_id = str(payload.get("data", {}).get("id") or payload.get("id") or "")
    if not mp_id:
        return HttpResponse(status=200)

    sdk = mercadopago.SDK(settings.MP_ACCESS_TOKEN)
    payment = sdk.payment().get(mp_id)
    if payment.get("status") != 200:
        return HttpResponse(status=200)

    p = payment["response"]
    status = p.get("status")
    order = Order.objects.filter(provider_payment_id=str(p.get("id"))).first()
    if order:
        if status == "approved":
            order.status = "PAID"
        elif status in ("cancelled", "rejected", "refunded", "charged_back"):
            order.status = "CANCELED"
        order.save()

    return HttpResponse(status=200)

def download_pdf(request, pk: int):
    order = get_object_or_404(Order, pk=pk)
    if order.status != "PAID":
        return HttpResponse("Pedido ainda não pago.", status=403)

    pdf_path = os.path.join(settings.MEDIA_ROOT, "aulas_iniciante.pdf")
    if not os.path.exists(pdf_path):
        return HttpResponse("PDF não encontrado", status=404)

    return FileResponse(open(pdf_path, "rb"), as_attachment=True, filename="aulas_iniciante.pdf")

@csrf_exempt
def simulate_card_success(request):
    if request.method != "POST":
        return HttpResponseBadRequest("Use POST")
    try:
        data = json.loads(request.body or "{}")
        order_id = int(data.get("order_id"))
    except Exception:
        return JsonResponse({"error":"payload inválido"}, status=400)

    order = get_object_or_404(Order, pk=order_id)
    order.status = "PAID"
    order.save()
    return JsonResponse({"ok": True})


import os
import time

import requests
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Payment
from .permissions import IsInternalService
from .serializers import CreatePaymentSerializer, PaymentSerializer, PaymentWebhookSerializer


ORDER_SERVICE_URL = os.getenv("ORDER_SERVICE_URL", "http://order-service:8003")
INTERNAL_API_TOKEN = os.getenv("INTERNAL_API_TOKEN", "internal-secret")
REQUEST_TIMEOUT = float(os.getenv("SERVICE_REQUEST_TIMEOUT", "5"))
WEBHOOK_SECRET = os.getenv("PAYMENT_WEBHOOK_SECRET", "")


class HealthView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok", "service": "payment-service"})


class CreatePaymentView(APIView):
    permission_classes = [IsAuthenticated, IsInternalService]

    def post(self, request):
        serializer = CreatePaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        data = serializer.validated_data
        payment_method = data["payment_method"].lower()

        defaults = {
            "amount": data["amount"],
            "payment_method": payment_method,
            "status": Payment.STATUS_PENDING,
            "transaction_id": f"txn-{data['order_id']}-{int(time.time())}",
        }
        payment, created = Payment.objects.get_or_create(order_id=data["order_id"], defaults=defaults)
        if not created:
            payment.amount = data["amount"]
            payment.payment_method = payment_method

        if payment_method == "cod":
            payment.status = Payment.STATUS_SUCCESS
        else:
            payment.status = Payment.STATUS_PENDING

        payment.save()

        response_data = PaymentSerializer(payment).data
        if payment_method != "cod":
            response_data["payment_url"] = f"https://example-payment.local/pay/{payment.transaction_id}"

        return Response(response_data, status=status.HTTP_201_CREATED)


class PaymentWebhookView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        if WEBHOOK_SECRET:
            provided = request.headers.get("X-Webhook-Secret", "")
            if provided != WEBHOOK_SECRET:
                return Response({"detail": "Invalid webhook secret"}, status=status.HTTP_403_FORBIDDEN)

        serializer = PaymentWebhookSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        payment = Payment.objects.filter(order_id=data["order_id"]).first()
        if not payment:
            return Response({"detail": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)

        payment.status = data["status"]
        if data.get("transaction_id"):
            payment.transaction_id = data["transaction_id"]
        payment.save(update_fields=["status", "transaction_id", "updated_at"])

        if payment.status == Payment.STATUS_SUCCESS:
            try:
                requests.patch(
                    f"{ORDER_SERVICE_URL}/orders/{payment.order_id}/status/",
                    json={"status": "confirmed"},
                    headers={"X-Internal-Token": INTERNAL_API_TOKEN},
                    timeout=REQUEST_TIMEOUT,
                )
            except requests.RequestException:
                pass

        return Response({"processed": True, "payment": PaymentSerializer(payment).data})


class PaymentStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id: int):
        payment = Payment.objects.filter(order_id=order_id).first()
        if not payment:
            return Response({"detail": "Payment not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(PaymentSerializer(payment).data)

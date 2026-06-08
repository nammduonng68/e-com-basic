from django.urls import path

from .views import CreatePaymentView, HealthView, PaymentStatusView, PaymentWebhookView


urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("payments/create/", CreatePaymentView.as_view(), name="payments-create"),
    path("payments/webhook/", PaymentWebhookView.as_view(), name="payments-webhook"),
    path("payments/status/<int:order_id>/", PaymentStatusView.as_view(), name="payments-status"),
]

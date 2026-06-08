from django.urls import path

from .views import CreateShipmentView, HealthView, TrackingView, UpdateShipmentStatusView


urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("shipping/", CreateShipmentView.as_view(), name="shipping-create"),
    path("shipping/tracking/<str:tracking_number>/", TrackingView.as_view(), name="shipping-tracking"),
    path("shipping/<int:order_id>/status/", UpdateShipmentStatusView.as_view(), name="shipping-status"),
]

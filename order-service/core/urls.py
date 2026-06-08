from django.urls import path

from .views import HealthView, OrderCancelView, OrderDetailView, OrderListCreateView, OrderStatusView


urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("orders/", OrderListCreateView.as_view(), name="orders"),
    path("orders/<int:order_id>/", OrderDetailView.as_view(), name="order-detail"),
    path("orders/<int:order_id>/status/", OrderStatusView.as_view(), name="order-status"),
    path("orders/<int:order_id>/cancel/", OrderCancelView.as_view(), name="order-cancel"),
]

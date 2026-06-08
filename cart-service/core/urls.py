from django.urls import path

from .views import CartItemDetailView, CartItemView, CartView, HealthView


urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("cart/", CartView.as_view(), name="cart"),
    path("cart/items/", CartItemView.as_view(), name="cart-items"),
    path("cart/items/<int:product_id>/", CartItemDetailView.as_view(), name="cart-item-detail"),
]

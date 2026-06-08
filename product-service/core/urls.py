from django.urls import path
from rest_framework.routers import DefaultRouter

from .views import CategoryViewSet, HealthView, ProductViewSet


router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="category")
router.register("products", ProductViewSet, basename="product")

urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
]

urlpatterns += router.urls

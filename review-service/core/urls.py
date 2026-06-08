from django.urls import path

from .views import HealthView, ReviewDetailView, ReviewListCreateView


urlpatterns = [
    path("health/", HealthView.as_view(), name="health"),
    path("reviews/", ReviewListCreateView.as_view(), name="reviews"),
    path("reviews/<int:review_id>/", ReviewDetailView.as_view(), name="review-detail"),
]

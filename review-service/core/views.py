from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Review
from .permissions import IsOwnerOrAdmin
from .serializers import ReviewSerializer


class HealthView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok", "service": "review-service"})


class ReviewListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated()]

    def get(self, request):
        queryset = Review.objects.all().order_by("-created_at")
        product_id = request.query_params.get("product_id")
        user_id = request.query_params.get("user_id")
        if product_id:
            queryset = queryset.filter(product_id=product_id)
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        return Response(ReviewSerializer(queryset, many=True).data)

    def post(self, request):
        serializer = ReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        review = Review.objects.create(
            user_id=request.user.id,
            product_id=serializer.validated_data["product_id"],
            rating=serializer.validated_data["rating"],
            comment=serializer.validated_data.get("comment"),
        )
        return Response(ReviewSerializer(review).data, status=status.HTTP_201_CREATED)


class ReviewDetailView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [AllowAny()]
        return [IsAuthenticated(), IsOwnerOrAdmin()]

    def get(self, request, review_id: int):
        review = get_object_or_404(Review, id=review_id)
        return Response(ReviewSerializer(review).data)

    def patch(self, request, review_id: int):
        review = get_object_or_404(Review, id=review_id)
        self.check_object_permissions(request, review)
        serializer = ReviewSerializer(review, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

    def delete(self, request, review_id: int):
        review = get_object_or_404(Review, id=review_id)
        self.check_object_permissions(request, review)
        review.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

import os
import requests
from rest_framework import serializers

from .models import Category, Product


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name", "description"]


class ProductSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all(), source="category", write_only=True)
    category_name = serializers.SerializerMethodField()
    average_rating = serializers.SerializerMethodField()
    review_count = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "price",
            "stock",
            "category",
            "category_id",
            "category_name",
            "description",
            "image_url",
            "specifications",
            "average_rating",
            "review_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "category_name", "average_rating", "review_count", "created_at", "updated_at"]
    
    def get_category_name(self, obj):
        """Get category name from the related category object"""
        return obj.category.name if obj.category else None
    
    def get_average_rating(self, obj):
        """Get average rating from review service with error handling"""
        try:
            # Check if we're in a list context (many=True)
            # For lists, skip fetching to avoid N+1 problem
            if self.context.get('skip_reviews', False):
                return 0
            
            review_service_url = os.getenv("REVIEW_SERVICE_URL", "http://review-service:8007")
            response = requests.get(
                f"{review_service_url}/reviews/",
                params={"product_id": obj.id},
                timeout=1  # Reduced timeout
            )
            if response.status_code == 200:
                reviews = response.json()
                if reviews and len(reviews) > 0:
                    total_rating = sum(review.get("rating", 0) for review in reviews)
                    return round(total_rating / len(reviews), 1)
            return 0
        except Exception as e:
            # Silently fail and return 0 to avoid breaking the API
            return 0
    
    def get_review_count(self, obj):
        """Get review count from review service with error handling"""
        try:
            # Check if we're in a list context (many=True)
            # For lists, skip fetching to avoid N+1 problem
            if self.context.get('skip_reviews', False):
                return 0
            
            review_service_url = os.getenv("REVIEW_SERVICE_URL", "http://review-service:8007")
            response = requests.get(
                f"{review_service_url}/reviews/",
                params={"product_id": obj.id},
                timeout=1  # Reduced timeout
            )
            if response.status_code == 200:
                reviews = response.json()
                return len(reviews) if reviews else 0
            return 0
        except Exception as e:
            # Silently fail and return 0 to avoid breaking the API
            return 0

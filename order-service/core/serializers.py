import os
import requests
from rest_framework import serializers

from .models import Order, OrderItem


class OrderItemSerializer(serializers.ModelSerializer):
    product_name = serializers.SerializerMethodField()
    product_image = serializers.SerializerMethodField()
    
    class Meta:
        model = OrderItem
        fields = ["product_id", "product_name", "product_image", "quantity", "price_at_purchase"]
    
    def get_product_name(self, obj):
        """Fetch product name from product service"""
        try:
            product_service_url = os.getenv("PRODUCT_SERVICE_URL", "http://product-service:8001")
            response = requests.get(
                f"{product_service_url}/products/{obj.product_id}/",
                timeout=1
            )
            if response.status_code == 200:
                product = response.json()
                return product.get('name', f'Product #{obj.product_id}')
            return f'Product #{obj.product_id}'
        except Exception:
            return f'Product #{obj.product_id}'
    
    def get_product_image(self, obj):
        """Fetch product image from product service"""
        try:
            product_service_url = os.getenv("PRODUCT_SERVICE_URL", "http://product-service:8001")
            response = requests.get(
                f"{product_service_url}/products/{obj.product_id}/",
                timeout=1
            )
            if response.status_code == 200:
                product = response.json()
                return product.get('image_url')
            return None
        except Exception:
            return None


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "user_id",
            "total_price",
            "status",
            "shipping_address",
            "payment_method",
            "items",
            "created_at",
            "updated_at",
        ]


class CreateOrderSerializer(serializers.Serializer):
    shipping_address = serializers.CharField()
    payment_method = serializers.CharField(default="cod")
    carrier = serializers.CharField(default="ghn")


class UpdateOrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[choice[0] for choice in Order.STATUS_CHOICES])


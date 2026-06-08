import os
from decimal import Decimal

import requests
from django.shortcuts import get_object_or_404
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Order, OrderItem
from .permissions import IsAdminOrStaff
from .serializers import CreateOrderSerializer, OrderSerializer, UpdateOrderStatusSerializer


CART_SERVICE_URL = os.getenv("CART_SERVICE_URL", "http://cart-service:8002")
PRODUCT_SERVICE_URL = os.getenv("PRODUCT_SERVICE_URL", "http://product-service:8001")
PAYMENT_SERVICE_URL = os.getenv("PAYMENT_SERVICE_URL", "http://payment-service:8004")
SHIPPING_SERVICE_URL = os.getenv("SHIPPING_SERVICE_URL", "http://shipping-service:8005")
INTERNAL_API_TOKEN = os.getenv("INTERNAL_API_TOKEN", "internal-secret")
REQUEST_TIMEOUT = float(os.getenv("SERVICE_REQUEST_TIMEOUT", "5"))


def auth_headers_from_request(request):
    headers = {}
    authorization = request.headers.get("Authorization")
    if authorization:
        headers["Authorization"] = authorization
    return headers


def internal_headers():
    return {"X-Internal-Token": INTERNAL_API_TOKEN}


def release_reserved_items(reserved_items):
    for item in reserved_items:
        try:
            requests.post(
                f"{PRODUCT_SERVICE_URL}/products/{item['product_id']}/release/",
                json={"quantity": item["quantity"]},
                headers=internal_headers(),
                timeout=REQUEST_TIMEOUT,
            )
        except requests.RequestException:
            continue


class HealthView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok", "service": "order-service"})


class OrderListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        role = getattr(request.user, "role", "customer")
        queryset = Order.objects.all().order_by("-created_at") if role in {"admin", "staff"} else Order.objects.filter(user_id=request.user.id).order_by("-created_at")
        return Response(OrderSerializer(queryset, many=True).data)

    def post(self, request):
        serializer = CreateOrderSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            cart_response = requests.get(
                f"{CART_SERVICE_URL}/cart/",
                headers=auth_headers_from_request(request),
                timeout=REQUEST_TIMEOUT,
            )
            if cart_response.status_code != status.HTTP_200_OK:
                return Response({"detail": "Cannot fetch cart"}, status=status.HTTP_502_BAD_GATEWAY)

            cart_items = cart_response.json().get("items", [])
            if not cart_items:
                return Response({"detail": "Cart is empty"}, status=status.HTTP_400_BAD_REQUEST)

            reserved_items = []
            total_price = Decimal("0")

            for cart_item in cart_items:
                product_id = int(cart_item["product_id"])
                quantity = int(cart_item["quantity"])

                product_response = requests.get(f"{PRODUCT_SERVICE_URL}/products/{product_id}/", timeout=REQUEST_TIMEOUT)
                if product_response.status_code != status.HTTP_200_OK:
                    release_reserved_items(reserved_items)
                    return Response({"detail": f"Product {product_id} not found"}, status=status.HTTP_400_BAD_REQUEST)

                product_data = product_response.json()
                price = Decimal(str(product_data["price"]))

                reserve_response = requests.post(
                    f"{PRODUCT_SERVICE_URL}/products/{product_id}/reserve/",
                    json={"quantity": quantity},
                    headers=internal_headers(),
                    timeout=REQUEST_TIMEOUT,
                )
                if reserve_response.status_code != status.HTTP_200_OK:
                    release_reserved_items(reserved_items)
                    return Response(
                        {"detail": f"Cannot reserve product {product_id}", "service_response": reserve_response.json()},
                        status=status.HTTP_400_BAD_REQUEST,
                    )

                reserved_items.append({"product_id": product_id, "quantity": quantity, "price": price})
                total_price += price * quantity

            order = Order.objects.create(
                user_id=request.user.id,
                total_price=total_price,
                status=Order.STATUS_PENDING,
                shipping_address=serializer.validated_data["shipping_address"],
                payment_method=serializer.validated_data["payment_method"],
            )

            for item in reserved_items:
                OrderItem.objects.create(
                    order=order,
                    product_id=item["product_id"],
                    quantity=item["quantity"],
                    price_at_purchase=item["price"],
                )

            payment_response = requests.post(
                f"{PAYMENT_SERVICE_URL}/payments/create/",
                json={
                    "order_id": order.id,
                    "amount": str(total_price),
                    "payment_method": serializer.validated_data["payment_method"],
                },
                headers=internal_headers(),
                timeout=REQUEST_TIMEOUT,
            )
            if payment_response.status_code not in {status.HTTP_200_OK, status.HTTP_201_CREATED}:
                release_reserved_items(reserved_items)
                order.status = Order.STATUS_CANCELLED
                order.save(update_fields=["status", "updated_at"])
                return Response({"detail": "Payment initialization failed"}, status=status.HTTP_502_BAD_GATEWAY)

            payment_data = payment_response.json()
            if payment_data.get("status") == "success":
                order.status = Order.STATUS_CONFIRMED
                order.save(update_fields=["status", "updated_at"])
                requests.post(
                    f"{SHIPPING_SERVICE_URL}/shipping/",
                    json={
                        "order_id": order.id,
                        "carrier": serializer.validated_data["carrier"],
                        "address": serializer.validated_data["shipping_address"],
                    },
                    headers=internal_headers(),
                    timeout=REQUEST_TIMEOUT,
                )

            requests.delete(
                f"{CART_SERVICE_URL}/cart/",
                headers=auth_headers_from_request(request),
                timeout=REQUEST_TIMEOUT,
            )

            data = OrderSerializer(order).data
            data["payment"] = payment_data
            return Response(data, status=status.HTTP_201_CREATED)
        except requests.RequestException:
            return Response({"detail": "Service communication error"}, status=status.HTTP_502_BAD_GATEWAY)


class OrderDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, order_id: int):
        order = get_object_or_404(Order, id=order_id)
        role = getattr(request.user, "role", "customer")
        if role not in {"admin", "staff"} and order.user_id != request.user.id:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)
        return Response(OrderSerializer(order).data)


class OrderStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, order_id: int):
        is_internal = bool(getattr(request.user, "is_internal", False))
        role = getattr(request.user, "role", "customer")
        if not is_internal and role not in {"admin", "staff"}:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        order = get_object_or_404(Order, id=order_id)
        serializer = UpdateOrderStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        order.status = serializer.validated_data["status"]
        order.save(update_fields=["status", "updated_at"])
        return Response(OrderSerializer(order).data)


class OrderCancelView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, order_id: int):
        order = get_object_or_404(Order, id=order_id)
        role = getattr(request.user, "role", "customer")
        if role not in {"admin", "staff"} and order.user_id != request.user.id:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        if order.status in {Order.STATUS_CANCELLED, Order.STATUS_DELIVERED}:
            return Response({"detail": "Order cannot be cancelled"}, status=status.HTTP_400_BAD_REQUEST)

        reserved_items = [
            {"product_id": item.product_id, "quantity": item.quantity}
            for item in order.items.all()
        ]
        release_reserved_items(reserved_items)

        order.status = Order.STATUS_CANCELLED
        order.save(update_fields=["status", "updated_at"])
        return Response(OrderSerializer(order).data)

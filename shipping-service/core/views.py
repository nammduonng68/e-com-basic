import time

from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Shipment
from .permissions import IsAdminOrStaff, IsInternalService
from .serializers import CreateShipmentSerializer, ShipmentSerializer, UpdateShipmentStatusSerializer


class HealthView(APIView):
    permission_classes = [AllowAny]

    def get(self, request):
        return Response({"status": "ok", "service": "shipping-service"})


class CreateShipmentView(APIView):
    permission_classes = [IsAuthenticated, IsInternalService]

    def post(self, request):
        serializer = CreateShipmentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        shipment = Shipment.objects.filter(order_id=data["order_id"]).first()
        if shipment:
            return Response(ShipmentSerializer(shipment).data)

        tracking_number = f"TRK-{data['order_id']}-{int(time.time())}"
        shipment = Shipment.objects.create(
            order_id=data["order_id"],
            carrier=data["carrier"],
            address=data["address"],
            estimated_delivery_date=data.get("estimated_delivery_date"),
            tracking_number=tracking_number,
        )
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class TrackingView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, tracking_number: str):
        shipment = Shipment.objects.filter(tracking_number=tracking_number).first()
        if not shipment:
            return Response({"detail": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)
        return Response(ShipmentSerializer(shipment).data)


class UpdateShipmentStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def patch(self, request, order_id: int):
        is_internal = bool(getattr(request.user, "is_internal", False))
        role = getattr(request.user, "role", "customer")
        if not is_internal and role not in {"admin", "staff"}:
            return Response({"detail": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        shipment = Shipment.objects.filter(order_id=order_id).first()
        if not shipment:
            return Response({"detail": "Shipment not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = UpdateShipmentStatusSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        shipment.status = serializer.validated_data["status"]
        shipment.save(update_fields=["status", "updated_at"])
        return Response(ShipmentSerializer(shipment).data)

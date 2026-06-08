from rest_framework import serializers

from .models import Shipment


class ShipmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Shipment
        fields = [
            "order_id",
            "tracking_number",
            "carrier",
            "address",
            "status",
            "estimated_delivery_date",
            "created_at",
            "updated_at",
        ]


class CreateShipmentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(min_value=1)
    carrier = serializers.CharField(default="ghn")
    address = serializers.CharField()
    estimated_delivery_date = serializers.DateField(required=False)


class UpdateShipmentStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=[choice[0] for choice in Shipment.STATUS_CHOICES])

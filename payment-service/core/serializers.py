from rest_framework import serializers

from .models import Payment


class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = [
            "order_id",
            "amount",
            "status",
            "transaction_id",
            "payment_method",
            "created_at",
            "updated_at",
        ]


class CreatePaymentSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(min_value=1)
    amount = serializers.DecimalField(max_digits=12, decimal_places=2)
    payment_method = serializers.CharField(default="cod")


class PaymentWebhookSerializer(serializers.Serializer):
    order_id = serializers.IntegerField(min_value=1)
    status = serializers.ChoiceField(choices=[choice[0] for choice in Payment.STATUS_CHOICES])
    transaction_id = serializers.CharField(required=False, allow_blank=True)

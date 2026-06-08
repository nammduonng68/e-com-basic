from rest_framework import serializers

from .models import Review


class ReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Review
        fields = ["id", "user_id", "user_name", "product_id", "rating", "comment", "created_at", "updated_at"]
        read_only_fields = ["id", "user_id", "user_name", "created_at", "updated_at"]

    def validate_rating(self, value):
        if value < 1 or value > 5:
            raise serializers.ValidationError("Rating must be from 1 to 5")
        return value
    
    def get_user_name(self, obj):
        # For now, return a placeholder. In production, this would fetch from user service
        return f"User {obj.user_id}"

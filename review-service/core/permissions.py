from rest_framework.permissions import BasePermission


class IsOwnerOrAdmin(BasePermission):
    def has_object_permission(self, request, view, obj):
        role = getattr(request.user, "role", "customer")
        return bool(role == "admin" or obj.user_id == request.user.id)

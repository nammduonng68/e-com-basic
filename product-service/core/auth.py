import os

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import AuthenticationFailed


class ServiceUser:
    def __init__(self, user_id: int, role: str, username: str = "", is_internal: bool = False):
        self.id = user_id
        self.pk = user_id
        self.role = role
        self.username = username or f"user-{user_id}"
        self.is_internal = is_internal
        self.is_authenticated = True
        self.is_anonymous = False
        self.is_staff = role in {"admin", "staff"}
        self.is_superuser = role == "admin"

    def __str__(self) -> str:
        return self.username


class ServiceJWTAuthentication(JWTAuthentication):
    def authenticate(self, request):
        expected = os.getenv("INTERNAL_API_TOKEN", "")
        provided = request.headers.get("X-Internal-Token", "")

        if expected and provided:
            if provided != expected:
                raise AuthenticationFailed("Invalid internal token")
            return ServiceUser(0, "service", "internal-service", is_internal=True), None

        return super().authenticate(request)

    def get_user(self, validated_token):
        user_id = validated_token.get("user_id")
        if user_id is None:
            raise AuthenticationFailed("Token has no user_id")

        role = validated_token.get("role", "customer")
        username = validated_token.get("username", f"user-{user_id}")
        return ServiceUser(int(user_id), role, username)

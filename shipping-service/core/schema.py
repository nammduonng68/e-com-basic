from drf_spectacular.extensions import OpenApiAuthenticationExtension


class ServiceJWTAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "core.auth.ServiceJWTAuthentication"
    name = "jwtAuth"

    def get_security_definition(self, auto_schema):
        return {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }

from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"

    def ready(self):
        # Register drf-spectacular extensions (custom auth scheme mapping).
        import core.schema  # noqa: F401

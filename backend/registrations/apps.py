from django.apps import AppConfig

class RegistrationsConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "registrations"

    def ready(self):
        from django.conf import settings
        if getattr(settings, "IS_PREVIEW", False):
            from django.db.backends.signals import connection_created
            from .preview_guard import verify_preview_connection
            connection_created.connect(verify_preview_connection, dispatch_uid="mindclash_preview_isolation")

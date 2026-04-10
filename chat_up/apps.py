from django.apps import AppConfig


class ChatUpConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "chat_up"

    def ready(self):
        import chat_up.signals
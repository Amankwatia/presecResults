from django.db import models

from academics.models import TimeStampedModel


class BotAccessLog(TimeStampedModel):
    class Platforms(models.TextChoices):
        TELEGRAM = "telegram", "Telegram"
        WHATSAPP = "whatsapp", "WhatsApp"

    class Statuses(models.TextChoices):
        SUCCESS = "success", "Success"
        NOT_FOUND = "not_found", "Not found"
        NO_RESULT = "no_result", "No result"
        ERROR = "error", "Error"

    class ResponseTypes(models.TextChoices):
        TEXT = "text", "Text"
        PDF = "pdf", "PDF"

    platform = models.CharField(max_length=20, choices=Platforms.choices)
    student_id_input = models.CharField(max_length=50)
    chat_id = models.CharField(max_length=100, blank=True, null=True)
    status = models.CharField(max_length=20, choices=Statuses.choices)
    response_type = models.CharField(max_length=20, choices=ResponseTypes.choices)

    class Meta:
        ordering = ("-created_at",)

    def __str__(self):
        return f"{self.platform} - {self.student_id_input} - {self.status}"

from django.contrib import admin

from .models import BotAccessLog


@admin.register(BotAccessLog)
class BotAccessLogAdmin(admin.ModelAdmin):
    list_display = ("platform", "student_id_input", "status", "response_type", "created_at")
    list_filter = ("platform", "status", "response_type")
    search_fields = ("student_id_input", "chat_id")

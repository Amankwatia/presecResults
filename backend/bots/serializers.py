from rest_framework import serializers

from .models import BotAccessLog


class BotAccessLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = BotAccessLog
        fields = (
            "id",
            "platform",
            "student_id_input",
            "chat_id",
            "status",
            "response_type",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")

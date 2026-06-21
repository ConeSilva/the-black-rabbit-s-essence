from rest_framework import serializers
from .models import ChatMessage

class ChatMessageSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = ChatMessage
        fields = ['id', 'user', 'user_username', 'message', 'timestamp']
        read_only_fields = ['id', 'user', 'user_username', 'timestamp']
from django.urls import path
from .views import chat_api

urlpatterns = [
    path("chat_api/", chat_api, name="chat-api"), # 👉 endpoint del bot
]


# notifications/routing.py
from django.urls import re_path
from .consumers import OrderNotificationConsumer, TestConsumer

websocket_urlpatterns = [
    re_path(r"ws/notifications/$", OrderNotificationConsumer.as_asgi()),
    re_path(r"ws/test/$", TestConsumer.as_asgi()),
]

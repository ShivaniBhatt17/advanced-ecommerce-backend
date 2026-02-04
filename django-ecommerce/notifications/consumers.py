# notifications/consumers.py
from channels.generic.websocket import AsyncJsonWebsocketConsumer, AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
import json

User = get_user_model()

class OrderNotificationConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        user = self.scope["user"]
        if user and not user.is_anonymous:
            self.group_name = f"user_{user.id}"
        else:
            self.group_name = "test_group"

        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()
        await self.send_json({"message": f"Connected to {self.group_name}"})

    async def disconnect(self, code):
        await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def order_status(self, event):
        # event contains fields we sent from signal
        await self.send_json({
            "type": "order.status",
            "order_id": event.get("order_id"),
            "status": event.get("status"),
            "total_price": event.get("total_price"),
        })

class TestConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        await self.accept()
        await self.send_json({"message": "WebSocket connected!"})

    async def disconnect(self, code):
        pass

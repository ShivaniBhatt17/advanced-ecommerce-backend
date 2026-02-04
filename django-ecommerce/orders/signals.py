# orders/signals.py
from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Order
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
import json

@receiver(post_save, sender=Order)
def order_status_notification(sender, instance, created, **kwargs):
    if created:
        # Could send "order created" event
        pass
    else:
        # send a WebSocket message to channel for that user
        channel_layer = get_channel_layer()
        group_name = f"user_{instance.user.id}"
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                "type": "order.status",
                "order_id": instance.id,
                "status": instance.status,
                "total_price": str(instance.total_price),
            },
        )

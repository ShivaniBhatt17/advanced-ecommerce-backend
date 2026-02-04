from django.db.models.signals import post_save
from django.dispatch import receiver
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from orders.models import Order

@receiver(post_save, sender=Order)
def send_order_status_update(sender, instance, created, **kwargs):
    if not created:  # only when order is updated
        channel_layer = get_channel_layer()
        # group_name = [f"user_{instance.user.id}","test_group"] //for testing purpose
        group_name = [f"user_{instance.user.id}"]

        for group in group_name:

            async_to_sync(channel_layer.group_send)(
                group,
                {
                    "type": "order_status",
                    "order_id": instance.id,
                    "status": instance.status,
                    "total_price": str(instance.total_price),
                }
            )

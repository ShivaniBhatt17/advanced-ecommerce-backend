# orders/views.py
from rest_framework import viewsets, permissions,status
from .models import Order,OrderItem
from cart.models import CartItem
from .serializers import OrderSerializer
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.core.cache import cache
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Users can see their own orders; admin can see all
        user = self.request.user
        if user.is_staff:
            return Order.objects.prefetch_related("items__product").all()
        return Order.objects.filter(user=user).prefetch_related("items__product")

    def perform_create(self, serializer):
        serializer.save()

    @action(detail=False, methods=["post"], permission_classes=[permissions.IsAuthenticated])
    def checkout(self, request):
        user = request.user
        cart_items = CartItem.objects.filter(user=user)
        if not cart_items.exists():
            return Response({"detail": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        total = 0
        order_items_data = []
        for item in cart_items:
            if item.product.stock < item.quantity:
                return Response({"detail": f"{item.product.name} is out of stock or insufficient quantity."}, status=status.HTTP_400_BAD_REQUEST)
            order_items_data.append({"product": item.product, "quantity": item.quantity})
            total += item.product.price * item.quantity

        # Create Order
        order = Order.objects.create(user=user, total_price=total)
        for data in order_items_data:
            product = data["product"]
            qty = data["quantity"]
            product.stock -= qty
            product.save()

            cache.delete("products_list")
            cache.delete("categories_list")

            OrderItem.objects.create(order=order, product=product, quantity=qty, price=product.price)

        # Clear Cart
        cart_items.delete()

        # ✅ Send WebSocket notification to user
        channel_layer = get_channel_layer()
        group_name = f"user_{user.id}"
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                "type": "order_status",
                "order_id": order.id,
                "status": order.status,
                "total_price": float(order.total_price),
            }
        )

        return Response({"detail": "Order placed successfully", "order_id": order.id}, status=status.HTTP_201_CREATED)
    

    @action(detail=True, methods=["post"], permission_classes=[permissions.IsAdminUser])
    def set_status(self, request, pk=None):
        """
        Admin endpoint to set order status (pending -> shipped -> delivered)
        When status changes, notify the user via channels.
        """
        order = get_object_or_404(Order, pk=pk)
        status = request.data.get("status")
        if status not in dict(Order.STATUS_CHOICES):
            return Response({"detail": "Invalid status."}, status=400)
        order.status = status
        order.save()
        
        # ✅ Send WebSocket notification to user
        channel_layer = get_channel_layer()
        group_name = f"user_{order.user.id}"
        async_to_sync(channel_layer.group_send)(
            group_name,
            {
                "type": "order_status",
                "order_id": order.id,
                "status": order.status,
                "total_price": float(order.total_price),
            }
        )
        return Response({"detail": "Status updated."})

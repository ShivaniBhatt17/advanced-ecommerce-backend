# cart/views.py

from rest_framework import viewsets, permissions,status
from .models import CartItem
from .serializers import CartItemSerializer
from rest_framework.response import Response

class CartViewSet(viewsets.ModelViewSet):
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return CartItem.objects.filter(user=self.request.user).select_related("product")

    def perform_create(self, serializer):
        # If item already in cart, increment quantity
        product = serializer.validated_data["product"]
        quantity = serializer.validated_data.get("quantity", 1)
        cart_item, created = CartItem.objects.get_or_create(
            user=self.request.user, 
            product=product, 
            defaults={"quantity": quantity}
            )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
            
        return cart_item
    
    def list(self, request, *args, **kwargs):
        """
        Override list to include total price of cart
        """
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        
        # Calculate total price
        total_price = sum(item.product.price * item.quantity for item in queryset)

        return Response({
            "total_price": total_price,
            "items": serializer.data
        })

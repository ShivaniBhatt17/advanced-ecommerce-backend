# orders/serializers.py
from rest_framework import serializers
from .models import Order, OrderItem
from products.serializers import ProductSerializer
from products.models import Product
from django.db import transaction

class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(write_only=True, source="product", queryset=Product.objects.all())
    price = serializers.DecimalField(max_digits=12, decimal_places=2, read_only=True)  # make read-only
    class Meta:
        model = OrderItem
        fields = ["id", "product", "product_id", "quantity", "price"]

class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True)
    status = serializers.CharField(read_only=True)
    class Meta:
        model = Order
        fields = ["id", "user", "items", "total_price", "status", "created_at", "updated_at"]
        read_only_fields = ["user", "total_price", "status", "created_at", "updated_at"]

    def create(self, validated_data):
        items_data = validated_data.pop("items", [])
        user = self.context["request"].user
        with transaction.atomic():
            order = Order.objects.create(user=user, total_price=0)
            total = 0
            for item in items_data:
                product = item["product"]
                qty = item["quantity"]
                # check stock
                if product.stock < qty:
                    raise serializers.ValidationError(f"Product {product.name} does not have enough stock.")
                # deduct stock
                product.stock -= qty
                product.save()
                price = product.price
                total += price * qty
                OrderItem.objects.create(order=order, product=product, quantity=qty, price=price)
            order.total_price = total
            order.save()
            # send notification about order created (via channels) - we'll do via signals
            return order

# cart/serializers.py
from rest_framework import serializers
from .models import CartItem
from products.models import Product 
from products.serializers import ProductSerializer

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    product_id = serializers.PrimaryKeyRelatedField(
        write_only=True,
        source="product",
        queryset=Product.objects.all()
        )

    class Meta:
        model = CartItem
        fields = ["id", "product", "product_id", "quantity"]

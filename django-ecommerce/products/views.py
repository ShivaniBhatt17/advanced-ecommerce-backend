# products/views.py
from django.shortcuts import render
from rest_framework import viewsets, permissions, filters, status
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.core.cache import cache
from .models import Category, Product
from .serializers import CategorySerializer, ProductSerializer
from django.shortcuts import get_object_or_404

CACHE_TIMEOUT = 60 * 60  # 1 hour

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]  # only admin can manage categories

    def list(self, request, *args, **kwargs):
        cache_key = "categories_all"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)
        
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data
        cache.set(cache_key, data, CACHE_TIMEOUT)
        return Response(data)
        
class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related("category").all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.IsAdminUser]  # restrict create/update/delete to admin
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = {
        "price": ["gte", "lte"],
        "category__id": ["exact"],
        "stock": ["gte", "lte"],
    }
    search_fields = ["name", "description"]
    ordering_fields = ["price", "created_at"]

    def list(self, request, *args, **kwargs):
        # Build cache key with query params to cache filtered lists separately
        params = request.query_params.urlencode()
        cache_key = f"product_list:{params or 'all'}:page={request.query_params.get('page',1)}"
        cached = cache.get(cache_key)
        if cached:
            return Response(cached)
        qs = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(qs)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            response = self.get_paginated_response(serializer.data)
            # cache **only the paginated data dictionary**
            cache.set(cache_key, response.data, CACHE_TIMEOUT)
            return response
        else:
            serializer = self.get_serializer(qs, many=True)
            data = serializer.data
            cache.set(cache_key, data, CACHE_TIMEOUT)
            return Response(data)
            
    
    # Support for bulk create in list
    def create(self, request, *args, **kwargs):
        many = isinstance(request.data, list)  # check if bulk
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        return Response(serializer.data, status=status.HTTP_201_CREATED)


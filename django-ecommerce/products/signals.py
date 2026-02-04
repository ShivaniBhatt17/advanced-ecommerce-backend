# products/signals.py
from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from .models import Product, Category
from django.core.cache import cache

@receiver([post_save, post_delete], sender=Product)
def clear_product_cache(sender, instance, **kwargs):
    # naive approach: clear product list caches and relevant category cache
    keys = cache.keys("product_list:*") if hasattr(cache, "keys") else []
    for k in keys:
        cache.delete(k)
    cache.delete("categories_all")
    # also delete per-product cache if used:
    cache.delete(f"product:{instance.id}")

@receiver([post_save, post_delete], sender=Category)
def clear_category_cache(sender, instance, **kwargs):
    cache.delete("categories_all")
    keys = cache.keys("product_list:*") if hasattr(cache, "keys") else []
    for k in keys:
        cache.delete(k)

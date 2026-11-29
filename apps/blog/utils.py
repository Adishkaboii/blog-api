from typing import Any

from django.core.cache import cache
from django.db.models import QuerySet
from django.utils.text import slugify
from rest_framework.serializers import BaseSerializer

from apps.blog.models import Post

BASE_SLUG_LENGTH = 45
MAX_SLUG_LENGTH = 50
CACHE_TIMEOUT_SECONDS = 10 * 60
CATEGORIES_CACHE_KEY = "categories"
TAGS_CACHE_KEY = "tags"

def generate_unique_slug(title: str) -> str:
    """Generate a unique slug for a post based on its title."""
    base_slug = slugify(title)[:BASE_SLUG_LENGTH].rstrip("-") or "post"
    slug = base_slug
    suffix = 2

    while Post.objects.filter(slug=slug).exists():
        ending = f"-{suffix}"
        slug = f"{base_slug[:MAX_SLUG_LENGTH - len(ending)]}{ending}"
        suffix += 1

    return slug

def get_cached_list(
    cache_key: str,
    queryset: QuerySet,
    serializer_class: type[BaseSerializer],
) -> list[dict[str, Any]]:
    """Return cached data or serialize and cache a queryset"""
    data = cache.get(cache_key)

    if data is None:
        serializer = serializer_class(queryset, many=True)
        data = list(serializer.data)
        cache.set(cache_key, data, timeout=CACHE_TIMEOUT_SECONDS)

    return data
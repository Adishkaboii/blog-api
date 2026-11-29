from django.db.models import Count, Q, QuerySet
from django.shortcuts import get_object_or_404
from rest_framework.request import Request
from rest_framework.serializers import BaseSerializer

from apps.blog.models import Post


class SerializerValidationMixin:
    """Provide reusable serializer validation."""

    @staticmethod
    def validate_serializer(serializer: BaseSerializer) -> None:
        serializer.is_valid(raise_exception=True)


class PostLookupMixin:
    """Provide optimized post queries n post lookup."""

    @staticmethod
    def get_post_queryset() -> QuerySet[Post]:
        return (
            Post.objects
            .select_related("author", "category")
            .prefetch_related("tags")
            .annotate(comments_count=Count("comments"))
            .order_by("-created_at", "-id")
        )

    def get_post(self, request: Request, pk: str, published_only: bool = False) -> Post:
        queryset = self.get_post_queryset()

        visibility = Q(status=Post.Status.PUBLISHED)

        if not published_only and request.user.is_authenticated:
            visibility |= Q(author=request.user)

        queryset = queryset.filter(visibility)

        return get_object_or_404(queryset, pk=pk)
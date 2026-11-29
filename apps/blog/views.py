# Create your views here.

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, BasePermission
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet

from apps.blog.models import Category, Comment, Post, Tag
from apps.blog.pagination import PostPagination
from apps.blog.permissions import IsAuthorOrStaff
from apps.blog.serializers import (
    CategorySerializer,
    CommentSerializer,
    PostDetailSerializer,
    PostListSerializer,
    PostWriteSerializer,
    TagSerializer,
)
from apps.blog.tasks import send_new_comment_email
from apps.blog.utils import (
    CATEGORIES_CACHE_KEY,
    TAGS_CACHE_KEY,
    get_cached_list,
)
from apps.mixins import PostLookupMixin, SerializerValidationMixin


class CategoryViewSet(ViewSet):
    """ViewSet for managing categories."""

    permission_classes = (AllowAny,)

    def list(self, request: Request) -> Response:
        """List all categories."""
        data = get_cached_list(
            CATEGORIES_CACHE_KEY,
            Category.objects.order_by("name"),
            CategorySerializer,
        )
        return Response(data, status=status.HTTP_200_OK)


class TagViewSet(ViewSet):
    """ViewSet for managing tags."""

    permission_classes = (AllowAny,)

    def list(self, request: Request) -> Response:
        """List all tags."""
        data = get_cached_list(
            TAGS_CACHE_KEY,
            Tag.objects.order_by("name"),
            TagSerializer,
        )
        return Response(data, status=status.HTTP_200_OK)


class PostViewSet(PostLookupMixin, SerializerValidationMixin, ViewSet):
    """Endpoints for blog posts."""

    lookup_value_regex = r"[0-9]+"

    def get_permissions(self) -> list[BasePermission]:
        if self.action in ("list", "retrieve"):
            return [AllowAny()]

        if self.action == "comments" and self.request.method in (
            "GET", "HEAD", "OPTIONS"
        ):
            return [AllowAny()]

        permissions = super().get_permissions()

        if self.action in ("partial_update", "destroy"):
            permissions.append(IsAuthorOrStaff())

        return permissions

    def list(self, request: Request) -> Response:
        """List all posts."""
        queryset = self.get_post_queryset().filter(status=Post.Status.PUBLISHED)

        category = request.query_params.get("category")

        if category:
            queryset = queryset.filter(category__slug=category)

        paginator = PostPagination()

        page = paginator.paginate_queryset(queryset, request, view=self)
        serializer = PostListSerializer(page, many=True)

        return paginator.get_paginated_response(serializer.data)

    def retrieve(self, request: Request, pk: str) -> Response:
        """Retrieve a single post."""
        post = self.get_post(request, pk)
        serializer = PostDetailSerializer(post)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request: Request) -> Response:
        """Create a new post."""
        serializer = PostWriteSerializer(data=request.data)
        self.validate_serializer(serializer)

        post  = serializer.save(author=request.user)
        post = self.get_post(request, str(post.pk))

        return Response(
            PostDetailSerializer(post).data,
            status=status.HTTP_201_CREATED,
        )

    def partial_update(
        self,
        request: Request,
        pk: str,
    ) -> Response:
        """Update an existing post."""
        post = self.get_post(request, pk)
        self.check_object_permissions(request, post)

        serializer = PostWriteSerializer(
            post,
            data=request.data,
            partial=True,
        )

        self.validate_serializer(serializer)
        serializer.save()

        post = self.get_post(request, pk)

        return Response(
            PostDetailSerializer(post).data,
            status=status.HTTP_200_OK,
        )

    def destroy(self, request: Request, pk: str) -> Response:
        """Delete an existing post."""
        post = self.get_post(request, pk)
        self.check_object_permissions(request, post)

        post.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=True,
        methods=["get", "post"],
        url_path="comments",
    )
    def comments(self, request: Request, pk: str) -> Response:
        """List comments or create a new comment"""
        post = self.get_post(
            request,
            pk,
            published_only=True,
        )

        if request.method in ("GET", "HEAD"):
            comments = (
                Comment.objects
                .filter(post=post)
                .select_related("author")
                .order_by("created_at", "id")
            )

            serializer = CommentSerializer(comments, many=True)

            return Response(
                serializer.data,
                status=status.HTTP_200_OK,
            )

        serializer = CommentSerializer(data=request.data)
        self.validate_serializer(serializer)

        comment = serializer.save(
            post=post,
            author=request.user,
        )
        send_new_comment_email.delay(comment.id)

        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED,
        )
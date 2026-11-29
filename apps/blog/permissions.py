from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView

from apps.blog.models import Post


class IsAuthorOrStaff(BasePermission):
    """
    Custom permission to allow only the author of a post or staff users to edit it.
    """

    def has_object_permission(self, request: Request, view: APIView, obj: Post) -> bool:
        # Allow read-only access for any request
        if request.method == "DELETE":
            return obj.author_id == request.user.id or request.user.is_staff

        return obj.author_id == request.user.id
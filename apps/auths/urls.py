from django.urls import path
from rest_framework.routers import SimpleRouter

from apps.auths.views import CustomTokenRefreshView, UserViewSet

router = SimpleRouter(trailing_slash=False)
router.register(r'users', UserViewSet, basename='user')

urlpatterns = [
    path(
        "token/refresh",
        CustomTokenRefreshView.as_view(),
        name="token_refresh"
    ),
    *router.urls,
]
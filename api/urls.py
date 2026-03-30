# api/urls.py

from django.urls import path, include
from .views import CheckPermissionView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    # ── Swagger / OpenAPI ──────────────────────────────────────
    path('schema/', SpectacularAPIView.as_view(), name='schema'),
    path(
        'docs/',
        SpectacularSwaggerView.as_view(url_name='schema'),
        name='swagger-ui'
    ),
    path(
        'redoc/',
        SpectacularRedocView.as_view(url_name='schema'),
        name='redoc'
    ),

    # ── Auth (JWT) ─────────────────────────────────────────────
    path('auth/login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),


    # ✅ Add this line
    path('check-permission/', CheckPermissionView.as_view(), name='check-permission'),


    # ── App Routers ────────────────────────────────────────────
    path('', include('accounts.urls')),
    path('', include('roles.urls')),
    path('', include('permissions.urls')),
]
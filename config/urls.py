from django.contrib import admin
from django.urls import include, path
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from apps.patients.views import PatientViewSet
from apps.users.views import EmailTokenObtainPairView, UserViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("patients", PatientViewSet, basename="patient")


@api_view(["GET"])
@permission_classes([AllowAny])
def api_index(request):
    return Response(
        {
            "name": "NobleSmile Backend API",
            "version": "v1",
            "auth": {
                "token": request.build_absolute_uri("/api/v1/auth/token/"),
                "refresh": request.build_absolute_uri("/api/v1/auth/token/refresh/"),
                "verify": request.build_absolute_uri("/api/v1/auth/token/verify/"),
            },
            "resources": {
                "users": request.build_absolute_uri("/api/v1/users/"),
                "patients": request.build_absolute_uri("/api/v1/patients/"),
            },
        }
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", api_index, name="api_index"),
    path("api/v1/", include(router.urls)),
    path("api/v1/auth/token/", EmailTokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/v1/auth/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("api/v1/auth/token/verify/", TokenVerifyView.as_view(), name="token_verify"),
]

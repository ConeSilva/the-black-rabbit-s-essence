from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from products.views import home

from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi

from cart.api.views import OrderListAPIView
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

schema_view = get_schema_view(
    openapi.Info(
        title="Mercadito API",
        default_version="v1",
        description="Documentación de la API",
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
)


def redirect_old_login(request):
    return redirect("/accounts/login/")


urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),

    # ---------------- Rutas web ----------------
    path("productos/", include("products.urls")),
    path("carrito/", include("cart.urls")),
    path("usuarios/", include("users.urls")),   # SOLO perfil/editar

    # ---------------- Rutas API ----------------
    path("api/users/", include("users.api.urls")),
    path("api/products/", include("products.api.urls")),
    path("api/presupuestos/", include("presupuestos.api.urls")),
    path("api/cart/", include("cart.api.urls")),
    path("api/scraping/", include("scraping.api.urls")),
    path("api/orders/", OrderListAPIView.as_view(), name="api-orders"),

    # ---------------- Auth (allauth + JWT) ----------------
    path("accounts/", include("allauth.urls")),

    path("api/token/", TokenObtainPairView.as_view(), name="token_obtain_pair"),
    path("api/token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),

    # redirecciones viejas de login
    path("usuarios/login/", redirect_old_login),
    path("login/", redirect_old_login),

    # ---------------- Swagger + Chat ----------------
    path(
        "swagger/",
        schema_view.with_ui("swagger", cache_timeout=0),
        name="schema-swagger-ui",
    ),
    path("chat/", include("chat.urls")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

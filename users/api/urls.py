from django.urls import path
from users.views import mi_perfil
from .verify_views import verify_email

urlpatterns = [
    path("perfil/", mi_perfil, name="api-user-profile"),
    path("verify/<str:token>/", verify_email, name="api-verify-email"),
]

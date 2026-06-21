from django.urls import path
from .views import mi_perfil, editar_perfil
from .api.verify_views import verify_email

urlpatterns = [
    path("perfil/", mi_perfil, name="user-profile"),
    path("perfil/editar/", editar_perfil, name="user-profile-edit"),
    path("verify/<str:token>/", verify_email, name="verify-email"),
]

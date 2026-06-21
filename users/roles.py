from django.contrib.auth.models import Group
from django.contrib.auth import get_user_model

ROLE_COMPRADOR = "comprador"
ROLE_VENDEDOR = "vendedor"
ROLE_ADMIN_LOCAL = "admin_local"


def user_has_role(user, role_name: str) -> bool:
    if not user.is_authenticated:
        return False
    return user.groups.filter(name=role_name).exists()


def es_comprador(user) -> bool:
    return user_has_role(user, ROLE_COMPRADOR)


def es_vendedor(user) -> bool:
    return user_has_role(user, ROLE_VENDEDOR)


def es_admin_local(user) -> bool:
    return user.is_staff or user_has_role(user, ROLE_ADMIN_LOCAL)

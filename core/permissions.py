from rest_framework import permissions
from users.roles import es_vendedor, es_admin_local


class IsSellerOrReadOnly(permissions.BasePermission):
    """
    Permite lectura a cualquiera.
    Solo usuarios con rol 'vendedor' o admin_local pueden escribir.
    """

    def has_permission(self, request, view):
        # GET, HEAD, OPTIONS → siempre permitidos
        if request.method in permissions.SAFE_METHODS:
            return True

        user = request.user
        return es_vendedor(user) or es_admin_local(user)

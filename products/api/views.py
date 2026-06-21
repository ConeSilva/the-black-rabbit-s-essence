from rest_framework import viewsets, permissions
from products.models import Product
from .serializers import ProductSerializer

from core.permissions import IsSellerOrReadOnly          
from users.roles import es_admin_local                  


class IsOwnerOrReadOnly(permissions.BasePermission):
    """
    A nivel objeto:
    - lectura para todos
    - escritura sólo si es dueño del producto o admin_local
    """
    def has_object_permission(self, request, view, obj):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.usuario == request.user or es_admin_local(request.user)


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.all().order_by("-creado")
    serializer_class = ProductSerializer
    # Primero chequea rol (vendedor/admin), después dueño del producto
    permission_classes = [IsSellerOrReadOnly, IsOwnerOrReadOnly]

    def perform_create(self, serializer):
        # Asigna automáticamente el usuario dueño del producto
        serializer.save(usuario=self.request.user)

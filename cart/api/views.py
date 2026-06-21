from django.conf import settings
from django.shortcuts import get_object_or_404

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import permissions, status

from drf_yasg.utils import swagger_auto_schema
import mercadopago

from cart.models import Carrito, ItemCarrito, Pedido
from products.models import Product
from .serializers import CarritoSerializer, CartAddItemSerializer, PedidoSerializer


def _obtener_o_crear_carrito(usuario):
    carrito, _ = Carrito.objects.get_or_create(usuario=usuario)
    return carrito


class CartDetailAPIView(APIView):
    """
    GET /api/cart/  -> devuelve el carrito del usuario autenticado
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        carrito = _obtener_o_crear_carrito(request.user)
        serializer = CarritoSerializer(carrito)
        return Response(serializer.data)


class CartAddItemAPIView(APIView):
    """
    POST /api/cart/add/
    Body JSON: { "product_id": 1, "cantidad": 2 }
    """
    permission_classes = [permissions.IsAuthenticated]

    @swagger_auto_schema(
        request_body=CartAddItemSerializer,
        responses={200: CarritoSerializer},
        operation_description="Agrega un producto al carrito.",
    )
    def post(self, request):
        product_id = request.data.get("product_id")
        cantidad = request.data.get("cantidad", 1)

        if product_id is None:
            return Response(
                {"detail": "Falta 'product_id'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            cantidad = int(cantidad)
        except (TypeError, ValueError):
            cantidad = 1

        if cantidad < 1:
            cantidad = 1

        producto = get_object_or_404(Product, pk=product_id)
        carrito = _obtener_o_crear_carrito(request.user)

        item, created = ItemCarrito.objects.get_or_create(
            carrito=carrito,
            producto=producto,
            defaults={"cantidad": cantidad},
        )
        if not created:
            item.cantidad += cantidad
            item.save()

        serializer = CarritoSerializer(carrito)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CartItemUpdateAPIView(APIView):
    """
    PATCH /api/cart/item/<id>/
    Body JSON: { "cantidad": 3 }

    DELETE /api/cart/item/<id>/ -> elimina el ítem
    """
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        carrito = _obtener_o_crear_carrito(request.user)
        item = get_object_or_404(ItemCarrito, pk=pk, carrito=carrito)

        cantidad = request.data.get("cantidad")
        if cantidad is None:
            return Response(
                {"detail": "Falta 'cantidad'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            cantidad = int(cantidad)
        except (TypeError, ValueError):
            return Response(
                {"detail": "La cantidad debe ser un entero."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if cantidad <= 0:
            item.delete()
        else:
            item.cantidad = cantidad
            item.save()

        serializer = CarritoSerializer(carrito)
        return Response(serializer.data)

    def delete(self, request, pk):
        carrito = _obtener_o_crear_carrito(request.user)
        item = get_object_or_404(ItemCarrito, pk=pk, carrito=carrito)
        item.delete()

        serializer = CarritoSerializer(carrito)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CartClearAPIView(APIView):
    """
    POST /api/cart/clear/ -> vacía el carrito
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        carrito = _obtener_o_crear_carrito(request.user)
        carrito.items.all().delete()

        serializer = CarritoSerializer(carrito)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CartPayAPIView(APIView):
    """
    POST /api/cart/pay/ -> crea preferencia de pago en MercadoPago
    y devuelve la URL de checkout (init_point).
    """
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        carrito = _obtener_o_crear_carrito(request.user)

        if not carrito.items.exists():
            return Response(
                {"detail": "El carrito está vacío."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        access_token = settings.MERCADOPAGO_ACCESS_TOKEN
        if not access_token:
            return Response(
                {"detail": "Mercado Pago no está configurado."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # Armamos los ítems igual que en la vista web
        items = []
        for item in carrito.items.select_related("producto"):
            items.append(
                {
                    "title": item.producto.nombre,
                    "quantity": int(item.cantidad),
                    "unit_price": float(item.producto.precio),
                    "currency_id": "ARS",
                }
            )

        preference_data = {
            "items": items,
            "back_urls": {
                "success": settings.SITE_URL + "/carrito/pago-exitoso/",
                "failure": settings.SITE_URL + "/carrito/pago-fallido/",
                "pending": settings.SITE_URL + "/carrito/pago-pendiente/",
            },
        }

        sdk = mercadopago.SDK(access_token)

        try:
            result = sdk.preference().create(preference_data)
        except Exception as exc:
            return Response(
                {"detail": f"Mercado Pago error: {exc}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        status_mp = result.get("status", 0)
        if status_mp != 201:
            return Response(
                {
                    "detail": "Error al crear preferencia de pago.",
                    "error": result.get("response"),
                },
                status=status_mp or status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        preference = result["response"]
        init_point = preference.get("sandbox_init_point") or preference.get("init_point")

        if not init_point:
            return Response(
                {"detail": "No se recibió la URL de pago (init_point)."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        return Response(
            {
                "init_point": init_point,
                "preference_id": preference.get("id"),
                "total": carrito.total_precio(),
            },
            status=status.HTTP_201_CREATED,
        )

class OrderListAPIView(APIView):
    """
    GET /api/orders/ -> lista de pedidos del usuario autenticado
    """
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        pedidos = Pedido.objects.filter(usuario=request.user).order_by("-creado_en")
        serializer = PedidoSerializer(pedidos, many=True)
        return Response(serializer.data)

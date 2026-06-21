from rest_framework import serializers
from cart.models import Carrito, ItemCarrito, Pedido, ItemPedido
from products.models import Product
from products.api.serializers import ProductSerializer


class ItemCarritoSerializer(serializers.ModelSerializer):
    # Datos completos del producto (solo lectura)
    producto = ProductSerializer(read_only=True)
    # Para escribir, usamos solo el id del producto
    producto_id = serializers.PrimaryKeyRelatedField(
        queryset=Product.objects.all(),
        source="producto",
        write_only=True,
    )
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = ItemCarrito
        fields = ["id", "producto", "producto_id", "cantidad", "subtotal"]

    def get_subtotal(self, obj):
        return obj.subtotal


class CarritoSerializer(serializers.ModelSerializer):
    items = ItemCarritoSerializer(many=True, read_only=True)
    total_items = serializers.SerializerMethodField()
    total_precio = serializers.SerializerMethodField()

    class Meta:
        model = Carrito
        fields = ["id", "total_items", "total_precio", "items"]

    def get_total_items(self, obj):
        return obj.total_items()

    def get_total_precio(self, obj):
        return obj.total_precio()


# Serializer simple para que Swagger sepa qué JSON espera /cart/add/
class CartAddItemSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    cantidad = serializers.IntegerField(min_value=1, default=1)


class ItemPedidoSerializer(serializers.ModelSerializer):
    producto = ProductSerializer(read_only=True)

    class Meta:
        model = ItemPedido
        fields = ["id", "producto", "nombre_producto",
                  "precio_unitario", "cantidad", "subtotal"]


class PedidoSerializer(serializers.ModelSerializer):
    items = ItemPedidoSerializer(many=True, read_only=True)

    class Meta:
        model = Pedido
        fields = [
            "id",
            "numero_pedido",
            "creado_en",
            "estado",
            "total",
            "payment_id",
            "status_mp",
            "preference_id",
            "items",
        ]


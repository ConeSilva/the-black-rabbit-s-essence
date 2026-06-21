from django.contrib import admin
from .models import Carrito, ItemCarrito, Pedido, ItemPedido


class ItemCarritoInline(admin.TabularInline):
    model = ItemCarrito
    extra = 0


@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    list_display = ("usuario", "total_items", "total_precio")
    inlines = [ItemCarritoInline]


@admin.register(ItemCarrito)
class ItemCarritoAdmin(admin.ModelAdmin):
    list_display = ("carrito", "producto", "cantidad")


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ("numero_pedido", "usuario", "estado", "estado_envio", "total", "creado_en")
    list_filter = ("estado", "estado_envio", "creado_en")
    inlines = [ItemPedidoInline]

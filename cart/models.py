from django.db import models
from django.conf import settings
from products.models import Product
from decimal import Decimal
import uuid


class Carrito(models.Model):
    usuario = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="carrito",
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Carrito de {self.usuario.username}"

    def total_items(self):
        # Cantidad total de unidades en el carrito
        return sum(item.cantidad for item in self.items.all())

    def total_precio(self):
        # Suma de todos los subtotales usando Decimal
        total = Decimal("0.00")
        for item in self.items.select_related("producto"):
            total += item.subtotal
        return total


class ItemCarrito(models.Model):
    carrito = models.ForeignKey(
        Carrito,
        on_delete=models.CASCADE,
        related_name="items",
    )
    producto = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name="items_en_carritos",
    )
    cantidad = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("carrito", "producto")

    def __str__(self):
        return f"{self.cantidad} x {self.producto.nombre}"

    @property
    def subtotal(self):
        return self.producto.precio * self.cantidad


class Pedido(models.Model):
    ESTADO_CHOICES = [
        ("pendiente", "Pendiente"),
        ("pagado", "Pagado"),
        ("fallido", "Fallido"),
    ]

    ESTADO_ENVIO_CHOICES = [
        ("preparando", "Preparando"),
        ("enviado", "Enviado"),
        ("recibido", "Recibido"),
    ]

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="pedidos",
    )
    numero_pedido = models.CharField(
        max_length=20,
        unique=True,
        editable=False,
    )
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    estado = models.CharField(
        max_length=20,
        choices=ESTADO_CHOICES,
        default="pendiente",
    )

    estado_envio = models.CharField(
        max_length=20,
        choices=ESTADO_ENVIO_CHOICES,
        default="preparando",
    )

    total = models.DecimalField(max_digits=10, decimal_places=2)

    # Campos para guardar info de Mercado Pago
    payment_id = models.CharField(max_length=100, blank=True, null=True)
    status_mp = models.CharField(max_length=50, blank=True, null=True)
    preference_id = models.CharField(max_length=100, blank=True, null=True)

    def save(self, *args, **kwargs):
        if not self.numero_pedido:
            self.numero_pedido = f"PED-{uuid.uuid4().hex[:8].upper()}"
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Pedido {self.numero_pedido} - {self.usuario}"


class ItemPedido(models.Model):
    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.CASCADE,
        related_name="items",
    )
    producto = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    nombre_producto = models.CharField(max_length=100)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad = models.PositiveIntegerField()
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        self.subtotal = self.precio_unitario * self.cantidad
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.cantidad} x {self.nombre_producto}"

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.conf import settings
from django.http import HttpResponse

import mercadopago

from products.models import Product
from .models import Carrito, ItemCarrito, Pedido, ItemPedido

from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4

from django.urls import reverse  

# ---------- Helpers ----------

def _obtener_o_crear_carrito(usuario):
    carrito, _ = Carrito.objects.get_or_create(usuario=usuario)
    return carrito


# ---------- Vistas de carrito (web) ----------

@login_required
def ver_carrito(request):
    carrito = _obtener_o_crear_carrito(request.user)
    items = carrito.items.select_related("producto")
    total = carrito.total_precio()

    return render(
        request,
        "cart/detail.html",
        {
            "carrito": carrito,
            "items": items,
            "total": total,
        },
    )


@login_required
def agregar_al_carrito(request, product_id):
    carrito = _obtener_o_crear_carrito(request.user)
    producto = get_object_or_404(Product, pk=product_id)

    cantidad = request.POST.get("cantidad", "1")
    try:
        cantidad = int(cantidad)
    except ValueError:
        cantidad = 1
    if cantidad < 1:
        cantidad = 1

    item, created = ItemCarrito.objects.get_or_create(
        carrito=carrito,
        producto=producto,
        defaults={"cantidad": cantidad},
    )
    if not created:
        item.cantidad += cantidad
        item.save()

    return redirect("cart-detail")


@login_required
@require_POST
def eliminar_item_carrito(request, item_id):
    carrito = _obtener_o_crear_carrito(request.user)
    item = get_object_or_404(ItemCarrito, pk=item_id, carrito=carrito)
    item.delete()
    return redirect("cart-detail")


@login_required
@require_POST
def actualizar_item_carrito(request, item_id):
    carrito = _obtener_o_crear_carrito(request.user)
    item = get_object_or_404(ItemCarrito, pk=item_id, carrito=carrito)

    cantidad = request.POST.get("cantidad", "1")
    try:
        cantidad = int(cantidad)
    except ValueError:
        cantidad = 1

    if cantidad <= 0:
        item.delete()
    else:
        item.cantidad = cantidad
        item.save()

    return redirect("cart-detail")


@login_required
@require_POST
def vaciar_carrito(request):
    carrito = _obtener_o_crear_carrito(request.user)
    carrito.items.all().delete()
    return redirect("cart-detail")


# ---------- Vistas de Mercado Pago ----------

@login_required
@require_POST
def iniciar_pago_mercadopago(request):
    carrito = _obtener_o_crear_carrito(request.user)

    # Si el carrito está vacío, volvemos al detalle
    if not carrito.items.exists():
        return redirect("cart-detail")

    access_token = settings.MERCADOPAGO_ACCESS_TOKEN
    if not access_token:
        return HttpResponse(
            "Mercado Pago no está configurado (MERCADOPAGO_ACCESS_TOKEN vacío).",
            status=500,
        )

    # Armamos los ítems para la preferencia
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
        "auto_return": "approved",
    }

    sdk = mercadopago.SDK(access_token)
    result = sdk.preference().create(preference_data)

    if result.get("status") not in (200, 201):
        return HttpResponse("Error al crear la preferencia de pago.", status=500)

    preference = result["response"]
    init_point = preference.get("sandbox_init_point") or preference.get("init_point")

    if not init_point:
        return HttpResponse("No se recibió la URL de pago (init_point).", status=500)

    # Redirigimos al checkout de Mercado Pago
    return redirect(init_point)


@login_required
def pago_exitoso(request):
    payment_id = request.GET.get("payment_id")
    status = request.GET.get("status")
    preference_id = request.GET.get("preference_id")

    # Obtenemos el carrito del usuario
    carrito = _obtener_o_crear_carrito(request.user)

    # Si el carrito está vacío, mostramos una pantalla básica
    if not carrito.items.exists():
        return render(
            request,
            "cart/payment_success_empty.html",
            {
                "payment_id": payment_id,
                "status": status,
                "preference_id": preference_id,
            },
        )

    # Crear el pedido
    pedido = Pedido.objects.create(
        usuario=request.user,
        total=carrito.total_precio(),
        estado="pagado",
        payment_id=payment_id,
        status_mp=status,
        preference_id=preference_id,
    )

    # Crear los items de pedido a partir del carrito
    for item in carrito.items.select_related("producto"):
        ItemPedido.objects.create(
            pedido=pedido,
            producto=item.producto,
            nombre_producto=item.producto.nombre,
            precio_unitario=item.producto.precio,
            cantidad=item.cantidad,
        )

    # Vaciar carrito
    carrito.items.all().delete()

    # Mandamos todo al template fachero
    context = {
        "pedido": pedido,
        "payment_id": payment_id,
        "status": status,
        "preference_id": preference_id,
    }
    return render(request, "cart/payment_success.html", context)



@login_required
def pago_fallido(request):
    return render(request, "cart/payment_failure.html")


@login_required
def pago_pendiente(request):
    return render(request, "cart/payment_pending.html")


@login_required
def ver_ticket(request, pedido_id):
    pedido = get_object_or_404(Pedido, pk=pedido_id, usuario=request.user)
    return render(request, "cart/ticket.html", {"pedido": pedido})


@login_required
def mis_pedidos(request):
    pedidos = (
        Pedido.objects
        .filter(usuario=request.user)
        .order_by("-creado_en")
    )
    return render(request, "cart/mis_pedidos.html", {"pedidos": pedidos})


# ---------- Factura PDF ----------

@login_required
def factura_pdf(request, pedido_id):
    pedido = get_object_or_404(Pedido, pk=pedido_id, usuario=request.user)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 50

    # -------- Encabezado --------
    p.setFont("Helvetica-Bold", 14)
    p.drawString(50, y, f"Factura - Pedido {pedido.numero_pedido}")
    y -= 30

    # -------- Datos del comprador (perfil) --------
    user = pedido.usuario
    profile = getattr(user, "profile", None)

    p.setFont("Helvetica", 10)
    p.drawString(50, y, f"Fecha: {pedido.creado_en.strftime('%d/%m/%Y %H:%M')}")
    y -= 15

    nombre_cliente = (user.get_full_name() or user.username).strip()
    p.drawString(50, y, f"Cliente: {nombre_cliente}")
    y -= 15

    if user.email:
        p.drawString(50, y, f"Email: {user.email}")
        y -= 15

    domicilio = ""
    if profile and profile.domicilio:
        domicilio = profile.domicilio

    if domicilio:
        p.drawString(50, y, f"Domicilio: {domicilio}")
        y -= 15

    y -= 20

    # -------- Estados --------
    p.drawString(50, y, f"Estado pago: {pedido.get_estado_display()}")
    y -= 15
    p.drawString(50, y, f"Estado envío: {pedido.get_estado_envio_display()}")
    y -= 25

    # -------- Tabla de items --------
    p.setFont("Helvetica-Bold", 11)
    p.drawString(50, y, "Detalle de productos")
    y -= 20

    p.setFont("Helvetica", 10)
    p.drawString(50, y, "Producto")
    p.drawString(280, y, "Cant.")
    p.drawString(330, y, "P. unit.")
    p.drawString(420, y, "Subtotal")
    y -= 15
    p.line(50, y, width - 50, y)
    y -= 15

    for item in pedido.items.all():
        if y < 80:
            p.showPage()
            y = height - 50

            p.setFont("Helvetica-Bold", 10)
            p.drawString(50, y, "Producto")
            p.drawString(280, y, "Cant.")
            p.drawString(330, y, "P. unit.")
            p.drawString(420, y, "Subtotal")
            y -= 15
            p.line(50, y, width - 50, y)
            y -= 15

        p.setFont("Helvetica", 10)
        p.drawString(50, y, item.nombre_producto)
        p.drawString(280, y, str(item.cantidad))
        p.drawString(330, y, f"${item.precio_unitario}")
        p.drawString(420, y, f"${item.subtotal}")
        y -= 15

    y -= 20
    p.setFont("Helvetica-Bold", 11)
    p.drawString(420, y, f"Total: ${pedido.total}")

    p.showPage()
    p.save()
    buffer.seek(0)

    response = HttpResponse(buffer, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="factura_{pedido.numero_pedido}.pdf"'
    )
    return response

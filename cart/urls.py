from django.urls import path
from . import views

urlpatterns = [
    path("", views.ver_carrito, name="cart-detail"),
    path("agregar/<int:product_id>/", views.agregar_al_carrito, name="cart-add"),
    path("eliminar/<int:item_id>/", views.eliminar_item_carrito, name="cart-remove"),
    path("actualizar/<int:item_id>/", views.actualizar_item_carrito, name="cart-update"),
    path("vaciar/", views.vaciar_carrito, name="cart-clear"),

    # Mercado Pago
    path("pagar/", views.iniciar_pago_mercadopago, name="cart-pay"),
    path("pago-exitoso/", views.pago_exitoso, name="cart-pay-success"),
    path("pago-fallido/", views.pago_fallido, name="cart-pay-failure"),
    path("pago-pendiente/", views.pago_pendiente, name="cart-pay-pending"),
    path("ticket/<int:pedido_id>/", views.ver_ticket, name="cart-ticket"),
    
    path("mis-pedidos/", views.mis_pedidos, name="cart-my-orders"),

    path("factura/<int:pedido_id>/", views.factura_pdf, name="cart-invoice-pdf"),


]
    
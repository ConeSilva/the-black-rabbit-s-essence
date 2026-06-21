from .models import Carrito


def carrito_context(request):
    total_items = 0
    if request.user.is_authenticated:
        try:
            carrito = request.user.carrito
            total_items = carrito.total_items()
        except Carrito.DoesNotExist:
            total_items = 0
    return {"cart_total_items": total_items}

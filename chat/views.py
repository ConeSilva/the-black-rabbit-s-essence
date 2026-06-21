from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

# Diccionario de respuestas automáticas
RESPONSES = {
    "hola": "¡Hola! Bienvenido al mercadito. ¿Quieres saber cómo comprar o cómo vender?",
    "comprar": "Para comprar un producto, agrégalo al carrito y paga con MercadoPago.",
    "vender": "Para vender, sube tu producto desde la sección 'Agregar producto'.",
    "ayuda": "¿Necesitas una mano? Puedes escribirnos por WhatsApp al (+54) 11 7032-0753, o contactarnos al soporte@parfvmss.com",
}

# Vista para el chat normal
def chat_view(request):
    return render(request, 'chat/chat.html')

# Nueva vista para respuestas automáticas (sin guardar en DB)
@csrf_exempt
def chat_api(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            message = data.get("message", "").lower().strip()

            # Buscar respuesta automática
            response = RESPONSES.get(message)

            # Si no coincide exactamente, damos una respuesta genérica
            if not response:
                response = "Estoy aquí para ayudarte. Prueba con 'hola', 'comprar', 'vender' o 'ayuda'."

            return JsonResponse({"response": response})
        except Exception:
            return JsonResponse({"response": "Hubo un error procesando tu consulta."}, status=500)

    return JsonResponse({"response": "Método no permitido"}, status=405)

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from users.models import EmailVerification

def verify_email(request, token):
    verificacion = get_object_or_404(EmailVerification, token=token)

    # Eliminar el token marca al usuario como verificado
    verificacion.delete()

    messages.success(request, "Tu cuenta fue verificada correctamente ❤️")
    return redirect("/api/users/login/")

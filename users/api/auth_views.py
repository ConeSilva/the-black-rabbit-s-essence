from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from .forms import CustomUserCreationForm
from users.models import EmailVerification, CustomUser


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()

            # Bloquear si NO está verificado (si existe un token pendiente)
            if EmailVerification.objects.filter(user=user).exists():
                return render(request, "users/login.html", {
                    "form": form,
                    "error": "Tu cuenta aún no está verificada. Revisá tu correo."
                })

            login(request, user)
            return redirect("/")
    else:
        form = AuthenticationForm()

    return render(request, "users/login.html", {"form": form})


def register_view(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()  # crear usuario

            # Crear token de verificación
            verificacion = EmailVerification.objects.create(user=user)

            # URL de activación dinámica
            activation_link = request.build_absolute_uri(
                f"/api/users/verify/{verificacion.token}/"
            )

            # Enviar email real
            send_mail(
                subject="Activá tu cuenta en Mercadito",
                message=f"Hola {user.username}, hacé clic en el siguiente enlace para verificar tu cuenta:\n\n{activation_link}",
                from_email=settings.EMAIL_HOST_USER,
                recipient_list=[user.email],
            )

            return render(request, "users/check_email.html", {"email": user.email})

    else:
        form = CustomUserCreationForm()

    return render(request, "users/register.html", {"form": form})


def logout_view(request):
    logout(request)
    return redirect("/api/users/login/")


@login_required
def profile_view(request):
    return render(request, "users/profile.html", {"user": request.user})

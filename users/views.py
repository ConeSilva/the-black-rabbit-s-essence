from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.contrib import messages

from cart.models import Pedido
from .models import Profile

from django.contrib.auth.models import Group



@login_required
def mi_perfil(request):
    user = request.user
    
    profile, _ = Profile.objects.get_or_create(user=user)

    pedidos_recientes = (
        Pedido.objects
        .filter(usuario=user)
        .order_by("-creado_en")[:3]
    )

    context = {
        "user": user,
        "profile": profile,
        "pedidos_recientes": pedidos_recientes,
    }
    return render(request, "users/perfil.html", context)

@login_required
def editar_perfil(request):
    user = request.user
    profile, _ = Profile.objects.get_or_create(user=user)

    if request.method == "POST":
        # Datos básicos
        user.first_name = request.POST.get("first_name", "").strip()
        user.last_name = request.POST.get("last_name", "").strip()
        user.email = request.POST.get("email", "").strip()

        # ----- ROL: checkboxes -> grupos + rol -----
        is_buyer = bool(request.POST.get("rol_buyer"))
        is_seller = bool(request.POST.get("rol_seller"))

        # si desmarca ambas, forzamos rol mínimo = comprador
        if not is_buyer and not is_seller:
            is_buyer = True

        comprador_group, _ = Group.objects.get_or_create(name="comprador")
        vendedor_group, _ = Group.objects.get_or_create(name="vendedor")

        user.groups.remove(comprador_group, vendedor_group)

        if is_buyer:
            user.groups.add(comprador_group)
        if is_seller:
            user.groups.add(vendedor_group)

        # Actualizar campo rol para la UI
        if is_buyer and is_seller:
            user.rol = "both"
        elif is_seller:
            user.rol = "seller"
        elif is_buyer:
            user.rol = "buyer"

        # Perfil extra
        profile.domicilio = request.POST.get("domicilio", "").strip()

        if "avatar" in request.FILES:
            profile.avatar = request.FILES["avatar"]

        user.save()
        profile.save()
        messages.success(request, "Perfil actualizado correctamente.")
        return redirect("user-profile")

    context = {
        "user": user,
        "profile": profile,
    }
    return render(request, "users/editar_perfil.html", context)

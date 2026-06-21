from allauth.account.forms import SignupForm
from django import forms
from django.contrib.auth.models import Group
from .models import CustomUser


class CustomSignupForm(SignupForm):
    is_buyer = forms.BooleanField(
        label="Comprador",
        required=False,
    )
    is_seller = forms.BooleanField(
        label="Vendedor",
        required=False,
    )

    def clean(self):
        cleaned = super().clean()
        is_buyer = cleaned.get("is_buyer")
        is_seller = cleaned.get("is_seller")

        if not is_buyer and not is_seller:
            raise forms.ValidationError(
                "Elegí al menos una opción: comprador y/o vendedor."
            )
        return cleaned

    def save(self, request):
        user: CustomUser = super().save(request)

        is_buyer = self.cleaned_data.get("is_buyer")
        is_seller = self.cleaned_data.get("is_seller")

        # 1) Actualizamos rol (para mostrar en UI)
        if is_buyer and is_seller:
            user.rol = "both"
        elif is_seller:
            user.rol = "seller"
        else:
            user.rol = "buyer"
        user.save()

        # 2) Actualizamos grupos (para permisos reales)
        comprador_group, _ = Group.objects.get_or_create(name="comprador")
        vendedor_group, _ = Group.objects.get_or_create(name="vendedor")

        if is_buyer:
            user.groups.add(comprador_group)
        if is_seller:
            user.groups.add(vendedor_group)

        return user

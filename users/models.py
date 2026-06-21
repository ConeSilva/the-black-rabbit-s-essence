from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.crypto import get_random_string
from django.conf import settings
from django.db.models.signals import post_save
from django.dispatch import receiver


class CustomUser(AbstractUser):

    ROLE_CHOICES = [
        ("buyer", "Comprador"),
        ("seller", "Vendedor"),
        ("both", "Comprador y vendedor"),
    ]

    rol = models.CharField(
        max_length=10,
        choices=ROLE_CHOICES,
        default="buyer",
        verbose_name="Rol",
    )

    groups = models.ManyToManyField(
        "auth.Group",
        related_name="customuser_set",
        blank=True,
        verbose_name="groups",
        help_text="The groups this user belongs to.",
    )
    user_permissions = models.ManyToManyField(
        "auth.Permission",
        related_name="customuser_set",
        blank=True,
        verbose_name="user permissions",
        help_text="Specific permissions for this user.",
    )

    def __str__(self):
        return self.email or self.username

    def is_verified_seller(self) -> bool:
        """
        Devuelve True si:
        - el usuario tiene rol vendedor/ambos, y
        - tiene al menos un email verificado en allauth.

        Útil para mostrar el badge "Vendedor verificado".
        """
        if self.rol not in ("seller", "both"):
            return False

        try:
            from allauth.account.models import EmailAddress
        except ImportError:
            return False

        return EmailAddress.objects.filter(user=self, verified=True).exists()


class EmailVerification(models.Model):
    # Mejor usar AUTH_USER_MODEL que referenciar CustomUser directo
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="email_verifications",
    )
    token = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if not self.token:
            self.token = get_random_string(48)
        super().save(*args, **kwargs)

    def __str__(self):
        # por si el user no tiene email, usamos username
        return f"Token for {self.user.email or self.user.username}"


class Profile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="profile",
    )
    avatar = models.ImageField(upload_to="avatars/", blank=True, null=True)
    domicilio = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Perfil de {self.user.username}"


@receiver(post_save, sender=settings.AUTH_USER_MODEL)
def crear_o_actualizar_profile(sender, instance, created, **kwargs):
    if created:
        # cuando se crea un usuario nuevo, se crea el profile
        Profile.objects.create(user=instance)
    else:
        # si ya existe profile, lo guardamos; si por alguna razón no existe, lo creamos
        Profile.objects.get_or_create(user=instance)

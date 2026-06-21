from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Product(models.Model):
    TIPO_CHOICES = [
        ('dulce', 'Dulce'),
        ('amaderado', 'Amaderado'),
        ('floral', 'Floral'),
        ('oriental', 'Oriental'),
        ('citrico', 'Cítrico'),
    ]

    GENDER_CHOICES = [
        ("men", "Hombre"),
        ("women", "Mujer"),
        ("unisex", "Unisex"),
    ]

    usuario = models.ForeignKey(User, on_delete=models.CASCADE, related_name="productos")
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    imagen = models.ImageField(upload_to="productos/", blank=True, null=True)
    creado = models.DateTimeField(auto_now_add=True)
    descripcion = models.TextField(blank=True, null=True)

    genero = models.CharField(
        max_length=10,
        choices=GENDER_CHOICES,
        default="unisex",
        verbose_name="Género",
    )    

    ml = models.PositiveIntegerField(
        null=True,
        blank=True,
        verbose_name="Mililitros",
    )
    

    def __str__(self):
        return self.nombre

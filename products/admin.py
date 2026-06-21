from django.contrib import admin
from .models import Product

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("nombre", "precio", "tipo", "genero", "usuario", "creado")
    list_filter = ("tipo", "genero")
    search_fields = ("nombre", "usuario__username")

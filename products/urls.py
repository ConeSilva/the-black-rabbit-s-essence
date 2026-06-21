from django.urls import path
from .views import product_list, product_create, product_edit, product_delete, product_detail

urlpatterns = [
    path("", product_list, name="product-list"),
    path("create/", product_create, name="product-create"),
    path("<int:pk>/edit/", product_edit, name="product-edit"),
    path("<int:pk>/delete/", product_delete, name="product-delete"),
    path("<int:pk>/", product_detail, name="product-detail"),
]

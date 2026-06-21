from django.urls import path
from .views import (
    CartDetailAPIView,
    CartAddItemAPIView,
    CartItemUpdateAPIView,
    CartClearAPIView,
    CartPayAPIView,
    OrderListAPIView
)

urlpatterns = [
    path("", CartDetailAPIView.as_view(), name="api-cart-detail"),
    path("add/", CartAddItemAPIView.as_view(), name="api-cart-add"),
    path("item/<int:pk>/", CartItemUpdateAPIView.as_view(), name="api-cart-item"),
    path("clear/", CartClearAPIView.as_view(), name="api-cart-clear"),
    path("pay/", CartPayAPIView.as_view(), name="api-cart-pay"),
    path("orders/", OrderListAPIView.as_view(), name="api-orders"),  

]

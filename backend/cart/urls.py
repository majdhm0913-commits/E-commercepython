from django.urls import path

from .views import AddToCartView, CartDetailView, CartItemDeleteView, CartItemUpdateView

app_name = "cart"

urlpatterns = [
    path("", CartDetailView.as_view(), name="detail"),
    path("add/<int:product_id>/", AddToCartView.as_view(), name="add"),
    path("item/<int:item_id>/delete/", CartItemDeleteView.as_view(), name="item_delete"),
    path("item/<int:item_id>/update/", CartItemUpdateView.as_view(), name="item_update"),
]


from django.urls import path

from .views import ProductDetailView, ProductListView, ReviewCreateView

app_name = "products"

urlpatterns = [
    path("", ProductListView.as_view(), name="list"),
    path("<int:product_pk>/review/", ReviewCreateView.as_view(), name="review_add"),
    path("<int:pk>/", ProductDetailView.as_view(), name="detail"),
]

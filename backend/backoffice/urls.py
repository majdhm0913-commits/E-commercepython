from django.urls import path

from . import views

app_name = "backoffice"

urlpatterns = [
    path("", views.DashboardView.as_view(), name="dashboard"),
    # Catégories
    path("categories/", views.CategoryListView.as_view(), name="category_list"),
    path("categories/ajouter/", views.CategoryCreateView.as_view(), name="category_add"),
    path("categories/<int:pk>/modifier/", views.CategoryUpdateView.as_view(), name="category_edit"),
    path("categories/<int:pk>/supprimer/", views.CategoryDeleteView.as_view(), name="category_delete"),
    # Produits
    path("produits/", views.ProductListView.as_view(), name="product_list"),
    path("produits/ajouter/", views.ProductCreateView.as_view(), name="product_add"),
    path("produits/<int:pk>/modifier/", views.ProductUpdateView.as_view(), name="product_edit"),
    path("produits/<int:pk>/supprimer/", views.ProductDeleteView.as_view(), name="product_delete"),
    # Stock
    path("stock/", views.StockListView.as_view(), name="stock_list"),
    path("stock/<int:pk>/modifier/", views.StockUpdateView.as_view(), name="stock_edit"),
    # Commandes
    path("commandes/", views.OrderListView.as_view(), name="order_list"),
    path("commandes/<int:pk>/", views.OrderDetailView.as_view(), name="order_detail"),
    path("commandes/<int:pk>/statut/", views.OrderStatusUpdateView.as_view(), name="order_status"),
    # Avis
    path("avis/", views.ReviewListView.as_view(), name="review_list"),
    path("avis/<int:pk>/supprimer/", views.ReviewDeleteView.as_view(), name="review_delete"),
]

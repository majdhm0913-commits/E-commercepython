from django.urls import path

from .views import (
    CreateOrderView,
    OrderConfirmationView,
    OrderDetailView,
    OrderInvoicePdfView,
    OrderListView,
    SimulatedPaymentView,
)

app_name = "orders"

urlpatterns = [
    path("checkout/", CreateOrderView.as_view(), name="checkout"),
    path("payment/<int:pk>/", SimulatedPaymentView.as_view(), name="payment"),
    path("mes-commandes/", OrderListView.as_view(), name="list"),
    path("commande/<int:pk>/", OrderDetailView.as_view(), name="detail"),
    path(
        "commande/<int:pk>/facture.pdf",
        OrderInvoicePdfView.as_view(),
        name="invoice_pdf",
    ),
    path("commande/<int:pk>/merci/", OrderConfirmationView.as_view(), name="confirmation"),
]

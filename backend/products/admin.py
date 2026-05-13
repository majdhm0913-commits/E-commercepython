from django.contrib import admin
from django.urls import reverse
from django.utils.html import format_html

from .models import (
    Cart,
    CartItem,
    Category,
    OrderItem,
    Orders,
    Payment,
    Product,
    Recommendation,
    Review,
    StockMovement,
)


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ("name", "price", "category", "stock", "seuil_alerte", "image")
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "total",
        "status",
        "created_at",
        "shipping_address",
        "invoice_link",
    )
    list_filter = ("status",)
    search_fields = ("status", "user__username", "shipping_address")
    raw_id_fields = ("user",)
    readonly_fields = ("invoice_link",)

    @admin.display(description="Facture PDF")
    def invoice_link(self, obj):
        if not obj.pk or obj.status != "payee":
            return "—"
        url = reverse("orders:invoice_pdf", args=[obj.pk])
        return format_html(
            '<a href="{}" target="_blank" rel="noopener">Télécharger facture</a>',
            url,
        )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("quantity", "price", "product", "order")
    list_filter = ("order",)
    search_fields = ("product__name",)


@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ("created_at",)


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ("quantity", "product", "cart")
    list_filter = ("cart",)
    search_fields = ("product__name",)


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("order", "montant", "statut", "date")
    list_filter = ("statut", "date")
    search_fields = ("order__id",)


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "rating", "created_at")
    list_filter = ("rating", "created_at")
    search_fields = ("product__name", "user__username")


@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ("product", "user", "score", "reason")
    list_filter = ("score",)
    search_fields = ("product__name", "user__username")


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ("product", "quantity", "type_badge", "note", "date")
    list_filter = ("type", "date")
    search_fields = ("product__name", "note")
    ordering = ("-date",)
    readonly_fields = ("date",)

    @admin.display(description="Type")
    def type_badge(self, obj):
        if obj.type == "in":
            return format_html('<span class="badge text-bg-success">Entrée</span>')
        return format_html('<span class="badge text-bg-danger">Sortie</span>')

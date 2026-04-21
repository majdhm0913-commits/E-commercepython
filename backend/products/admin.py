from django.contrib import admin
from .models import Category, Product, Orders, OrderItem, Cart, CartItem, Payment, Review, Recommendation, StockMovement

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    prepopulated_fields = {'slug': ('name',)}

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'price', 'category', 'stock', 'seuil_alerte', 'image')
    list_filter = ('category',)
    search_fields = ('name',)

@admin.register(Orders)
class OrdersAdmin(admin.ModelAdmin):
    list_display = ('total', 'status', 'created_at', 'shipping_address')
    list_filter = ('status',)
    search_fields = ('status',)
@admin.register(OrderItem)    
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('quantity', 'price', 'product', 'order')
    list_filter = ('order',)
    search_fields = ('product__name',)
@admin.register(Cart)
class CartAdmin(admin.ModelAdmin):
    list_display = ('created_at',) 
@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    list_display = ('quantity', 'product', 'cart')
    list_filter = ('cart',)
    search_fields = ('product__name',)       

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('order', 'montant', 'statut', 'date')
    list_filter = ('statut', 'date')
    search_fields = ('order__id',)       

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'rating', 'created_at')
    list_filter = ('rating', 'created_at')
    search_fields = ('product__name', 'user__username')

@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ('product', 'user', 'score', 'reason')
    list_filter = ('score',)
    search_fields = ('product__name', 'user__username')

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'type', 'date')
    list_filter = ('type', 'date')
    search_fields = ('product__name',)       



from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from orders.utils import get_or_create_cart, summarize_cart_lines
from products.models import CartItem, Product
from users.mixins import SuperuserCannotShopMixin


class AddToCartView(SuperuserCannotShopMixin, View):
    def post(self, request, product_id: int):
        cart = get_or_create_cart(request)
        product = get_object_or_404(Product, pk=product_id)

        try:
            quantity = int(request.POST.get("quantity", 1))
        except ValueError:
            quantity = 1

        if quantity < 1:
            quantity = 1

        cart_item = CartItem.objects.filter(cart=cart, product=product).first()
        current_qty = cart_item.quantity if cart_item else 0
        new_qty = current_qty + quantity

        if product.stock <= 0:
            messages.error(request, "Ce produit est en rupture de stock.")
            return redirect("products:detail", pk=product.pk)

        if new_qty > product.stock:
            messages.error(
                request,
                f"Stock insuffisant. Disponible: {product.stock}.",
            )
            return redirect("products:detail", pk=product.pk)

        if cart_item:
            cart_item.quantity = new_qty
            cart_item.save(update_fields=["quantity"])
        else:
            CartItem.objects.create(cart=cart, product=product, quantity=quantity)

        messages.success(request, "Produit ajouté au panier.")
        return redirect("cart:detail")


class CartDetailView(SuperuserCannotShopMixin, View):
    def get(self, request):
        cart = get_or_create_cart(request)
        summary = summarize_cart_lines(cart)
        return render(
            request,
            "cart/detail.html",
            {
                "cart": cart,
                "items": summary.lines_cart,
                "total": summary.total,
            },
        )


class CartItemDeleteView(SuperuserCannotShopMixin, View):
    def post(self, request, item_id: int):
        cart = get_or_create_cart(request)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)
        item.delete()
        messages.success(request, "Produit supprimé du panier.")
        return redirect("cart:detail")


class CartItemUpdateView(SuperuserCannotShopMixin, View):
    def post(self, request, item_id: int):
        cart = get_or_create_cart(request)
        item = get_object_or_404(CartItem, pk=item_id, cart=cart)

        try:
            quantity = int(request.POST.get("quantity", item.quantity))
        except ValueError:
            quantity = item.quantity

        if quantity <= 0:
            item.delete()
            messages.success(request, "Produit supprimé du panier.")
            return redirect("cart:detail")

        if item.product and quantity > item.product.stock:
            messages.error(
                request,
                f"Stock insuffisant. Disponible: {item.product.stock}.",
            )
            return redirect("cart:detail")

        item.quantity = quantity
        item.save(update_fields=["quantity"])
        messages.success(request, "Quantité mise à jour.")
        return redirect("cart:detail")

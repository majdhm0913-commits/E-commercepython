from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import transaction
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views import View

from products.models import CartItem, OrderItem, Orders, Payment, Product, StockMovement
from users.mixins import SuperuserCannotShopMixin

from .forms import OrderForm
from .invoice_pdf import build_order_invoice_pdf
from .utils import get_or_create_cart, summarize_cart_lines


class CreateOrderView(LoginRequiredMixin, SuperuserCannotShopMixin, View):
    def get(self, request):
        cart = get_or_create_cart(request)
        summary = summarize_cart_lines(cart)

        if not summary.items:
            messages.info(request, "Ton panier est vide.")
            return redirect("cart:detail")

        form = OrderForm()
        return render(
            request,
            "orders/shipping.html",
            {
                "form": form,
                "items": summary.lines_checkout,
                "total": summary.total,
            },
        )

    def post(self, request):
        cart = get_or_create_cart(request)
        summary = summarize_cart_lines(cart)
        items = summary.items

        if not items:
            messages.info(request, "Ton panier est vide.")
            return redirect("cart:detail")

        form = OrderForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                "orders/shipping.html",
                {
                    "form": form,
                    "items": summary.lines_checkout,
                    "total": summary.total,
                },
            )

        shipping_address = form.cleaned_data["shipping_address"]

        with transaction.atomic():
            product_ids = [i.product_id for i in items if i.product_id]
            products = (
                Product.objects.select_for_update()
                .filter(id__in=product_ids)
                .in_bulk()
            )

            total = Decimal("0.00")
            for item in items:
                if not item.product_id:
                    continue
                product = products.get(item.product_id)
                if not product:
                    messages.error(request, "Un produit du panier n'existe plus.")
                    return redirect("cart:detail")
                if item.quantity > product.stock:
                    messages.error(
                        request,
                        f"Stock insuffisant pour {product.name}. Disponible: {product.stock}.",
                    )
                    return redirect("cart:detail")
                total += (product.price or Decimal("0.00")) * item.quantity

            order = Orders.objects.create(
                total=total,
                shipping_address=shipping_address,
                user=request.user,
            )

            for item in items:
                if not item.product_id:
                    continue
                product = products[item.product_id]

                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item.quantity,
                    price=product.price,
                )

                product.stock = product.stock - item.quantity
                product.save(update_fields=["stock"])
                StockMovement.objects.create(
                    product=product,
                    quantity=item.quantity,
                    type="out",
                    note=f"Commande #{order.id}",
                )

            CartItem.objects.filter(cart=cart).delete()

        messages.info(
            request,
            "Commande enregistrée. Régle le montant (simulation) pour valider ta commande.",
        )
        return redirect("orders:payment", pk=order.pk)


class SimulatedPaymentView(LoginRequiredMixin, SuperuserCannotShopMixin, View):
    """Paiement fictif : crée ou met à jour Payment (success) et passe la commande en payee."""

    def get(self, request, pk):
        order = get_object_or_404(Orders, pk=pk, user=request.user)
        if order.status != "en_attente":
            messages.info(request, "Cette commande n'attend plus de paiement.")
            return redirect("orders:confirmation", pk=order.pk)
        return render(request, "orders/payment.html", {"order": order})

    def post(self, request, pk):
        with transaction.atomic():
            order = get_object_or_404(
                Orders.objects.select_for_update(),
                pk=pk,
                user=request.user,
            )
            if order.status != "en_attente":
                messages.info(request, "Cette commande n'attend plus de paiement.")
                return redirect("orders:confirmation", pk=order.pk)

            payment, _created = Payment.objects.get_or_create(
                order=order,
                defaults={"montant": order.total, "statut": "pending"},
            )
            payment.montant = order.total
            payment.statut = "success"
            payment.save(update_fields=["montant", "statut"])

            order.status = "payee"
            order.save(update_fields=["status"])

        messages.success(request, "Paiement simulé réussi. Ta commande est payée.")
        return redirect("orders:confirmation", pk=order.pk)


class OrderConfirmationView(LoginRequiredMixin, SuperuserCannotShopMixin, View):
    def get(self, request, pk):
        order = get_object_or_404(Orders, pk=pk, user=request.user)
        return render(
            request,
            "orders/order_confirmation.html",
            {"order": order},
        )


class OrderListView(LoginRequiredMixin, SuperuserCannotShopMixin, View):
    def get(self, request):
        orders = Orders.objects.filter(user=request.user).order_by("-created_at")
        return render(
            request,
            "orders/order_list.html",
            {"orders": orders},
        )


class OrderDetailView(LoginRequiredMixin, SuperuserCannotShopMixin, View):
    def get(self, request, pk):
        order = get_object_or_404(
            Orders.objects.prefetch_related("items__product"),
            pk=pk,
            user=request.user,
        )
        lignes = []
        for line in order.items.all():
            if not line.product:
                continue
            unit = line.price or Decimal("0.00")
            lignes.append(
                {
                    "product": line.product,
                    "quantity": line.quantity,
                    "unit_price": unit,
                    "sub_total": unit * line.quantity,
                }
            )
        return render(
            request,
            "orders/order_detail.html",
            {"order": order, "items": lignes},
        )


class OrderInvoicePdfView(LoginRequiredMixin, View):
    """Facture PDF : propriétaire de la commande ou membre du staff (admin)."""

    def get(self, request, pk):
        order = get_object_or_404(
            Orders.objects.prefetch_related("items__product").select_related("user"),
            pk=pk,
        )
        if not (request.user.is_staff or order.user_id == request.user.id):
            return HttpResponseForbidden("Accès non autorisé.")
        if order.status != "payee":
            return HttpResponseForbidden(
                "La facture est disponible uniquement après paiement de la commande."
            )

        pdf_bytes = build_order_invoice_pdf(order)
        response = HttpResponse(pdf_bytes, content_type="application/pdf")
        response["Content-Disposition"] = (
            f'attachment; filename="facture_{order.id}.pdf"'
        )
        return response

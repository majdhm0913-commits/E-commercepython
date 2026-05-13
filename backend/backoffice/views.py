from decimal import Decimal

from django.contrib import messages
from django.db.models import F, Q, Sum
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.utils.text import slugify
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    ListView,
    TemplateView,
    UpdateView,
    View,
)

from products.models import Category, Orders, Product, Review, StockMovement
from products.services import best_sellers_with_units, record_stock_movement_admin_adjust

from .forms import CategoryForm, OrderStatusForm, ProductForm, StockQuickForm
from .mixins import SuperuserRequiredMixin


class DashboardView(SuperuserRequiredMixin, TemplateView):
    template_name = "backoffice/dashboard.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["nb_products"] = Product.objects.count()
        ctx["nb_orders"] = Orders.objects.count()
        ca = (
            Orders.objects.filter(status="payee")
            .aggregate(s=Sum("total"))
            .get("s")
        )
        ctx["revenue"] = ca or 0

        bests = best_sellers_with_units(5)
        ctx["best_sellers"] = bests

        ctx["recent_orders"] = (
            Orders.objects.select_related("user").order_by("-created_at")[:6]
        )

        low_qs = Product.objects.filter(stock__lte=F("seuil_alerte")).select_related(
            "category"
        )
        ctx["low_stock_count"] = low_qs.count()
        ctx["low_stock_products"] = low_qs.order_by("stock")[:6]

        ctx["recent_reviews"] = (
            Review.objects.select_related("user", "product")
            .order_by("-created_at")[:6]
        )

        pending = Orders.objects.filter(status="en_attente").count()
        ctx["alert_messages"] = []
        if low_qs.exists():
            ctx["alert_messages"].append(
                {
                    "level": "warning",
                    "text": f"{ctx['low_stock_count']} produit(s) sous ou au seuil d’alerte de stock.",
                }
            )
        if pending:
            ctx["alert_messages"].append(
                {
                    "level": "info",
                    "text": f"{pending} commande(s) en attente de paiement.",
                }
            )
        return ctx


class CategoryListView(SuperuserRequiredMixin, ListView):
    model = Category
    template_name = "backoffice/category_list.html"
    context_object_name = "categories"
    queryset = Category.objects.all().order_by("name")


class CategoryCreateView(SuperuserRequiredMixin, CreateView):
    model = Category
    form_class = CategoryForm
    template_name = "backoffice/category_form.html"
    success_url = reverse_lazy("backoffice:category_list")

    def form_valid(self, form):
        obj = form.save(commit=False)
        if not (obj.slug and str(obj.slug).strip()):
            obj.slug = slugify(obj.name) or "categorie"
        base = obj.slug
        i = 0
        while Category.objects.filter(slug=obj.slug).exists():
            i += 1
            obj.slug = f"{base}-{i}"
        obj.save()
        messages.success(self.request, "Catégorie créée.")
        return redirect(self.success_url)


class CategoryUpdateView(SuperuserRequiredMixin, UpdateView):
    model = Category
    form_class = CategoryForm
    template_name = "backoffice/category_form.html"
    success_url = reverse_lazy("backoffice:category_list")

    def form_valid(self, form):
        obj = form.save(commit=False)
        if not (obj.slug and str(obj.slug).strip()):
            obj.slug = slugify(obj.name) or obj.slug or "categorie"
        base = obj.slug
        i = 0
        while Category.objects.filter(slug=obj.slug).exclude(pk=obj.pk).exists():
            i += 1
            obj.slug = f"{base}-{i}"
        obj.save()
        messages.success(self.request, "Catégorie mise à jour.")
        return redirect(self.success_url)


class CategoryDeleteView(SuperuserRequiredMixin, DeleteView):
    model = Category
    template_name = "backoffice/category_confirm_delete.html"
    success_url = reverse_lazy("backoffice:category_list")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Catégorie supprimée.")
        return super().delete(request, *args, **kwargs)


class ProductListView(SuperuserRequiredMixin, ListView):
    model = Product
    template_name = "backoffice/product_list.html"
    context_object_name = "products"
    paginate_by = 20

    def get_queryset(self):
        qs = Product.objects.select_related("category").order_by("name")
        q = (self.request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(name__icontains=q) | Q(descriptions__icontains=q))
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["search_q"] = (self.request.GET.get("q") or "").strip()
        return ctx


class ProductCreateView(SuperuserRequiredMixin, CreateView):
    model = Product
    form_class = ProductForm
    template_name = "backoffice/product_form.html"
    success_url = reverse_lazy("backoffice:product_list")

    def form_valid(self, form):
        messages.success(self.request, "Produit créé.")
        return super().form_valid(form)


class ProductUpdateView(SuperuserRequiredMixin, UpdateView):
    model = Product
    form_class = ProductForm
    template_name = "backoffice/product_form.html"
    success_url = reverse_lazy("backoffice:product_list")

    def form_valid(self, form):
        old_stock = self.object.stock
        response = super().form_valid(form)
        record_stock_movement_admin_adjust(
            self.object,
            old_stock,
            self.object.stock,
            note="Mise à jour admin (fiche produit)",
        )
        messages.success(self.request, "Produit mis à jour.")
        return response


class ProductDeleteView(SuperuserRequiredMixin, DeleteView):
    model = Product
    template_name = "backoffice/product_confirm_delete.html"
    success_url = reverse_lazy("backoffice:product_list")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Produit supprimé.")
        return super().delete(request, *args, **kwargs)


class StockListView(SuperuserRequiredMixin, ListView):
    """Liste des stocks avec alerte si stock ≤ seuil."""

    model = Product
    template_name = "backoffice/stock_list.html"
    context_object_name = "products"
    queryset = Product.objects.select_related("category").order_by("name")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["stock_movements"] = (
            StockMovement.objects.select_related("product")
            .order_by("-date")[:50]
        )
        return ctx


class StockUpdateView(SuperuserRequiredMixin, UpdateView):
    model = Product
    form_class = StockQuickForm
    template_name = "backoffice/stock_form.html"
    success_url = reverse_lazy("backoffice:stock_list")

    def form_valid(self, form):
        old_stock = self.object.stock
        response = super().form_valid(form)
        record_stock_movement_admin_adjust(
            self.object,
            old_stock,
            self.object.stock,
            note="Mise à jour admin (stock)",
        )
        messages.success(self.request, "Stock mis à jour.")
        return response


class OrderListView(SuperuserRequiredMixin, ListView):
    model = Orders
    template_name = "backoffice/order_list.html"
    context_object_name = "orders"
    paginate_by = 25

    def get_queryset(self):
        qs = Orders.objects.select_related("user").order_by("-created_at")
        st = self.request.GET.get("status")
        if st in dict(Orders.STATUS_CHOICES):
            qs = qs.filter(status=st)
        q = (self.request.GET.get("q") or "").strip()
        if q:
            cond = Q(shipping_address__icontains=q) | Q(user__username__icontains=q)
            if q.isdigit():
                cond |= Q(pk=int(q))
            qs = qs.filter(cond)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["status_filter"] = self.request.GET.get("status") or ""
        ctx["search_q"] = (self.request.GET.get("q") or "").strip()
        ctx["status_choices"] = Orders.STATUS_CHOICES
        return ctx


class OrderDetailView(SuperuserRequiredMixin, DetailView):
    model = Orders
    template_name = "backoffice/order_detail.html"
    context_object_name = "order"

    def get_queryset(self):
        return Orders.objects.select_related("user").prefetch_related(
            "items__product",
        )

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["status_form"] = OrderStatusForm(initial={"status": self.object.status})
        order_lines = []
        for line in self.object.items.all():
            unit = line.price or Decimal("0")
            qty = line.quantity or 0
            order_lines.append(
                {
                    "line": line,
                    "subtotal": unit * qty,
                }
            )
        ctx["order_lines"] = order_lines
        return ctx


class OrderStatusUpdateView(SuperuserRequiredMixin, View):
    def post(self, request, pk):
        order = get_object_or_404(Orders, pk=pk)
        form = OrderStatusForm(request.POST)
        if form.is_valid():
            order.status = form.cleaned_data["status"]
            order.save(update_fields=["status"])
            messages.success(request, "Statut de la commande mis à jour.")
        else:
            messages.error(request, "Statut invalide.")
        return redirect("backoffice:order_detail", pk=pk)


class ReviewListView(SuperuserRequiredMixin, ListView):
    model = Review
    template_name = "backoffice/review_list.html"
    context_object_name = "reviews"
    paginate_by = 30
    queryset = Review.objects.select_related("user", "product").order_by("-created_at")


class ReviewDeleteView(SuperuserRequiredMixin, DeleteView):
    model = Review
    template_name = "backoffice/review_confirm_delete.html"
    success_url = reverse_lazy("backoffice:review_list")

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Avis supprimé.")
        return super().delete(request, *args, **kwargs)

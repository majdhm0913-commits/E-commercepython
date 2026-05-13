from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Avg, FloatField, Value
from django.db.models.functions import Cast, Coalesce
from django.shortcuts import get_object_or_404, redirect
from django.views import View
from django.views.generic import DetailView, ListView

from users.mixins import SuperuserCannotShopMixin

from .forms import ReviewForm
from .models import Category, Product, Review


class ProductListView(ListView):
    model = Product
    template_name = "products/product_list.html"
    context_object_name = "produits"

    def get_queryset(self):
        qs = Product.objects.select_related("category").all()

        category_id = self.request.GET.get("category")
        if category_id:
            try:
                cid = int(category_id)
            except ValueError:
                cid = None
            if cid and Category.objects.filter(pk=cid).exists():
                qs = qs.filter(category_id=cid)

        q = (self.request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(name__icontains=q)

        return qs.order_by("name")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["categories"] = Category.objects.all().order_by("name")

        context["current_category_id"] = None
        raw_cat = self.request.GET.get("category")
        if raw_cat:
            try:
                ic = int(raw_cat)
                if Category.objects.filter(pk=ic).exists():
                    context["current_category_id"] = ic
            except ValueError:
                pass

        context["current_q"] = (self.request.GET.get("q") or "").strip()
        return context


class ProductDetailView(DetailView):
    model = Product
    template_name = "products/product_detail.html"
    context_object_name = "product"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        product = self.object
        reviews = product.reviews.select_related("user").order_by("-created_at")
        context["reviews"] = reviews
        context["review_count"] = reviews.count()
        agg = product.reviews.aggregate(avg=Avg("rating"))
        avg = agg["avg"]
        if avg is not None:
            context["avg_rating"] = float(avg)
            context["avg_rounded"] = int(round(float(avg)))
        else:
            context["avg_rating"] = None
            context["avg_rounded"] = 0

        user = self.request.user
        if user.is_authenticated and not user.is_superuser:
            context["review_form"] = ReviewForm()
            context["has_reviewed"] = product.reviews.filter(user=user).exists()
        else:
            context["review_form"] = None
            context["has_reviewed"] = False

        # Recommandations : même catégorie, tri par moyenne des avis (float homogène), max 4
        if product.category_id:
            context["recommended_products"] = list(
                Product.objects.filter(category_id=product.category_id)
                .exclude(pk=product.pk)
                .annotate(
                    rec_score=Coalesce(
                        Cast(Avg("reviews__rating"), FloatField()),
                        Value(0.0, output_field=FloatField()),
                        output_field=FloatField(),
                    )
                )
                .order_by("-rec_score", "name")[:4]
            )
        else:
            context["recommended_products"] = []

        return context


class ReviewCreateView(LoginRequiredMixin, SuperuserCannotShopMixin, View):
    """Enregistre un avis (POST uniquement)."""

    def post(self, request, product_pk):
        product = get_object_or_404(Product, pk=product_pk)
        form = ReviewForm(request.POST)

        if Review.objects.filter(user=request.user, product=product).exists():
            messages.warning(request, "Tu as déjà publié un avis pour ce produit.")
            return redirect("products:detail", pk=product.pk)

        if form.is_valid():
            Review.objects.create(
                user=request.user,
                product=product,
                rating=form.cleaned_data["rating"],
                comment=form.cleaned_data["comment"].strip(),
            )
            messages.success(request, "Merci, ton avis a été publié.")
        else:
            messages.error(
                request,
                "Impossible d'enregistrer l'avis. Vérifie la note et le commentaire.",
            )

        return redirect("products:detail", pk=product.pk)

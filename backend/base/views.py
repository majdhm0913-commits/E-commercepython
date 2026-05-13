from django.shortcuts import render
from django.views import View

from products.models import Product
from products.services import best_seller_rows, products_in_bestseller_order


class HomeView(View):
    def get(self, request):
        rows = best_seller_rows(4)
        best_sellers = products_in_bestseller_order(rows)

        # Produits récents : pas de date de création sur le modèle → tri par id décroissant
        recent_products = list(
            Product.objects.select_related("category").order_by("-id")[:8]
        )

        return render(
            request,
            "base/home.html",
            {
                "best_sellers": best_sellers,
                "recent_products": recent_products,
            },
        )

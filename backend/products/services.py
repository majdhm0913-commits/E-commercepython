"""
Logique métier réutilisable (évite la duplication entre accueil et back-office).
"""

from django.db.models import Sum

from products.models import OrderItem, Product, StockMovement


def best_seller_rows(limit: int):
    """
    Agrégation des quantités vendues par produit (OrderItem), tri décroissant.
    Retourne une liste de dicts {"product_id", "units_sold"}.
    """
    return list(
        OrderItem.objects.filter(product_id__isnull=False)
        .values("product_id")
        .annotate(units_sold=Sum("quantity"))
        .order_by("-units_sold")[:limit]
    )


def products_in_bestseller_order(rows):
    """Liste de Product dans le même ordre que les lignes agrégées."""
    if not rows:
        return []
    ids = [r["product_id"] for r in rows]
    by_id = {
        p.pk: p
        for p in Product.objects.filter(pk__in=ids).select_related("category")
    }
    return [by_id[pk] for pk in ids if pk in by_id]


def best_sellers_with_units(limit: int):
    """Pour le dashboard : liste de tuples (Product, quantité_vendue)."""
    rows = best_seller_rows(limit)
    if not rows:
        return []
    ids = [r["product_id"] for r in rows]
    by_id = {p.pk: p for p in Product.objects.filter(pk__in=ids).select_related("category")}
    out = []
    for r in rows:
        p = by_id.get(r["product_id"])
        if p:
            out.append((p, r["units_sold"]))
    return out


def record_stock_movement_admin_adjust(product, old_stock: int, new_stock: int, note: str) -> None:
    """Crée un StockMovement si le stock a changé (back-office produit ou stock rapide)."""
    delta = new_stock - old_stock
    if delta == 0:
        return
    if delta > 0:
        StockMovement.objects.create(
            product=product,
            quantity=delta,
            type="in",
            note=note,
        )
    else:
        StockMovement.objects.create(
            product=product,
            quantity=abs(delta),
            type="out",
            note=note,
        )

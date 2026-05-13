from collections import namedtuple
from decimal import Decimal

from products.models import Cart, CartItem

CartLineSummary = namedtuple(
    "CartLineSummary",
    ("items", "total", "lines_cart", "lines_checkout"),
)


def get_or_create_cart(request) -> Cart:
    cart_id = request.session.get("cart_id")
    if cart_id:
        cart = Cart.objects.filter(pk=cart_id).first()
        if cart:
            return cart

    cart = Cart.objects.create()
    request.session["cart_id"] = cart.pk
    return cart


def summarize_cart_lines(cart: Cart) -> CartLineSummary:
    """
    Une seule requête / boucle pour le panier : lignes valides (produit encore lié),
    total, formats dict pour les templates panier et checkout.
    """
    items: list[CartItem] = []
    total = Decimal("0.00")
    lines_cart: list[dict] = []
    lines_checkout: list[dict] = []

    for item in (
        CartItem.objects.filter(cart=cart).select_related("product").order_by("id")
    ):
        if not item.product:
            continue
        price = item.product.price or Decimal("0.00")
        sub_total = price * item.quantity
        total += sub_total
        items.append(item)
        lines_cart.append(
            {
                "id": item.pk,
                "product": item.product,
                "quantity": item.quantity,
                "unit_price": item.product.price,
                "sub_total": sub_total,
            }
        )
        lines_checkout.append({"item": item, "sub_total": sub_total})

    return CartLineSummary(items, total, lines_cart, lines_checkout)


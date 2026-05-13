from django.contrib import messages
from django.shortcuts import redirect


class SuperuserCannotShopMixin:
    """
    Les superusers gèrent la boutique via le back-office uniquement :
    pas de panier, pas de commande client, pas d'avis en tant que client.
    """

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            messages.info(
                request,
                "Les comptes administrateur n’utilisent pas le panier ni la commande en ligne. "
                "Utilise le tableau de bord admin.",
            )
            return redirect("backoffice:dashboard")
        return super().dispatch(request, *args, **kwargs)

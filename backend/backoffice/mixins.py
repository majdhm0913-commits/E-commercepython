from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views import View


class SuperuserRequiredMixin:
    """Accès réservé aux utilisateurs connectés et superuser."""

    login_url = reverse_lazy("login")

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path(), login_url=str(self.login_url))
        if not request.user.is_superuser:
            messages.error(request, "Accès réservé aux administrateurs (superuser).")
            return redirect("home")
        return super().dispatch(request, *args, **kwargs)

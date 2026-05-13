"""URL configuration for backend project."""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path("admin-dashboard/", include("backoffice.urls")),
    path("accounts/", include("users.urls")),
    path("", include("base.urls")),
    path("products/", include("products.urls")),
    path("cart/", include("cart.urls")),
    path("", include("orders.urls")),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

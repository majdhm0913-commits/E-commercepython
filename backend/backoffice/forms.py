from django import forms
from django.core.exceptions import ValidationError

from products.models import Category, Orders, Product

_MAX_UPLOAD_BYTES = 3 * 1024 * 1024  # 3 Mo
_ALLOWED_IMAGE_TYPES = frozenset(
    {"image/jpeg", "image/png", "image/webp", "image/gif"}
)


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ("name", "slug")
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "slug": forms.TextInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["slug"].required = False

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if "\x00" in name:
            raise ValidationError("Caractères invalides.")
        return name

    def clean_slug(self):
        slug = (self.cleaned_data.get("slug") or "").strip()
        if "\x00" in slug:
            raise ValidationError("Caractères invalides.")
        return slug


class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = (
            "name",
            "descriptions",
            "price",
            "category",
            "stock",
            "seuil_alerte",
            "image",
        )
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "descriptions": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "price": forms.NumberInput(attrs={"class": "form-control", "step": "0.01"}),
            "category": forms.Select(attrs={"class": "form-select"}),
            "stock": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "seuil_alerte": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "image": forms.ClearableFileInput(attrs={"class": "form-control"}),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()
        if "\x00" in name:
            raise ValidationError("Caractères invalides.")
        return name

    def clean_descriptions(self):
        text = self.cleaned_data["descriptions"]
        if "\x00" in text:
            raise ValidationError("Caractères invalides.")
        return text.strip()

    def clean_image(self):
        image = self.cleaned_data.get("image")
        if not image:
            return image
        if getattr(image, "size", 0) > _MAX_UPLOAD_BYTES:
            raise ValidationError("Image trop lourde (maximum 3 Mo).")
        ctype = getattr(image, "content_type", None) or ""
        if ctype and ctype not in _ALLOWED_IMAGE_TYPES:
            raise ValidationError(
                "Format non autorisé. Utilise JPEG, PNG, WebP ou GIF."
            )
        return image


class OrderStatusForm(forms.Form):
    status = forms.ChoiceField(
        choices=Orders.STATUS_CHOICES,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Statut de la commande",
    )


class StockQuickForm(forms.ModelForm):
    """Mise à jour rapide du stock (même formulaire que produit, champs limités)."""

    class Meta:
        model = Product
        fields = ("stock", "seuil_alerte")
        widgets = {
            "stock": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "seuil_alerte": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
        }

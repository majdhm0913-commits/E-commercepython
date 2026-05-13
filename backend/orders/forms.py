from django import forms
from django.core.validators import ProhibitNullCharactersValidator


class OrderForm(forms.Form):
    shipping_address = forms.CharField(
        label="Adresse de livraison",
        min_length=5,
        max_length=250,
        validators=[ProhibitNullCharactersValidator()],
        error_messages={
            "min_length": "Indique une adresse plus complète (au moins 5 caractères).",
        },
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "maxlength": 250,
                "placeholder": "Rue, ville, code postal…",
            }
        ),
    )

    def clean_shipping_address(self):
        addr = self.cleaned_data["shipping_address"].strip()
        if "\x00" in addr:
            raise forms.ValidationError("Caractères non autorisés dans l’adresse.")
        return addr


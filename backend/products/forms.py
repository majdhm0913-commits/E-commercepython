from django import forms
from django.core.validators import ProhibitNullCharactersValidator


class ReviewForm(forms.Form):
    rating = forms.TypedChoiceField(
        choices=[
            (1, "1 étoile"),
            (2, "2 étoiles"),
            (3, "3 étoiles"),
            (4, "4 étoiles"),
            (5, "5 étoiles"),
        ],
        coerce=int,
        widget=forms.Select(attrs={"class": "form-select"}),
        label="Note",
    )
    comment = forms.CharField(
        label="Commentaire",
        min_length=3,
        max_length=2000,
        validators=[ProhibitNullCharactersValidator()],
        error_messages={
            "min_length": "Le commentaire est trop court (au moins 3 caractères).",
        },
        widget=forms.Textarea(
            attrs={
                "class": "form-control",
                "rows": 3,
                "maxlength": 2000,
                "placeholder": "Partage ton expérience avec ce produit…",
            }
        ),
    )

    def clean_comment(self):
        text = self.cleaned_data["comment"]
        # Normalise les fins de ligne (évite dénis de service léger / bruit)
        lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
        return "\n".join(lines)[:2000]

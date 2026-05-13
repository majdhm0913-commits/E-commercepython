from django import template

register = template.Library()


@register.filter
def stars_emoji(rating):
    """Convertit une note 1–5 (ou moyenne) en étoiles visuelles (⭐ / ☆)."""
    try:
        n = int(round(float(rating)))
    except (TypeError, ValueError):
        return ""
    n = max(0, min(5, n))
    return "⭐" * n + "☆" * (5 - n)

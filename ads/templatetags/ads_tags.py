from django import template
register = template.Library()

@register.filter
def dict_get(d, key):
    """Retorna d.get(key) se d for dict-like, senão None."""
    try:
        return d.get(key)
    except Exception:
        return None

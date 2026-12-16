from django import template

register = template.Library()


@register.filter
def split_comma(value):
    """Split a comma-separated string into trimmed non-empty values."""
    if not value:
        return []
    return [item.strip() for item in str(value).split(',') if item.strip()]

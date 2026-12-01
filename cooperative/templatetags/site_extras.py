from django import template
from django.urls import reverse
from django.utils.translation import get_language, override

register = template.Library()

def current_language(context):
    return (context.get("site_language") or get_language() or "en").split("-")[0]

@register.simple_tag(takes_context=True)
def localized(context, item, field_name, fallback=""):
    """Render a paired Nepali field when the current public URL is Nepali."""
    if item is None:
        return fallback
    language = current_language(context)
    if hasattr(item, "localized"):
        return item.localized(field_name, language, fallback)
    nepali_value = getattr(item, f"{field_name}_ne", "")
    if language == "ne" and nepali_value:
        return nepali_value
    return getattr(item, field_name, fallback) or fallback

@register.simple_tag(takes_context=True)
def site_url(context, view_name, *args, **kwargs):
    """Reverse a public URL in the same language as the current page."""
    with override(current_language(context)):
        return reverse(view_name, args=args, kwargs=kwargs)

@register.simple_tag(takes_context=True)
def language_url(context, language):
    """Return the equivalent English or Nepali URL without a cookie-only switch."""
    request = context["request"]
    path = request.get_full_path()
    target = language.split("-")[0]
    if target == "ne":
        return path if path.startswith("/ne/") else f"/ne{path}"
    if path == "/ne":
        return "/"
    return path[3:] if path.startswith("/ne/") else path

@register.filter
def phone_uri(value):
    """Keep dialable characters for phone links while retaining display text."""
    nepali_digits = str.maketrans("०१२३४५६७८९", "0123456789")
    normalized = str(value).translate(nepali_digits)
    return "".join(character for character in normalized if character.isdigit() or character == "+")


@register.simple_tag(takes_context=True)
def content_url(context, value):
    """Keep CMS-entered local links in the active public language."""
    if not value or not str(value).startswith("/"):
        return value
    path = str(value)
    language = current_language(context)
    if language == "ne" and not path.startswith("/ne/"):
        return f"/ne{path}"
    if language == "en" and path.startswith("/ne/"):
        return path[3:]
    return path

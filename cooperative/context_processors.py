from urllib.parse import urlencode

from django.conf import settings
from django.utils.translation import get_language

from .models import FooterLink, HomeSlide, InnerHeroPhoto, SiteSetting


def site_settings(request):
    """Make shared organization, navigation language, and footer data available."""
    base_url = getattr(settings, "SITE_URL", "").rstrip("/")
    canonical_url = f"{base_url}{request.path}" if base_url else request.build_absolute_uri(request.path)
    language = (get_language() or "en").split("-")[0]
    profile = SiteSetting.objects.order_by("id").first()
    map_embed_url = ""
    map_directions_url = ""
    if profile:
        if profile.latitude is not None and profile.longitude is not None:
            location_query = f"{profile.latitude},{profile.longitude}"
        else:
            location_query = ", ".join(str(value) for value in (
                profile.address, profile.locality, profile.region, profile.country,
            ) if value)

        if profile.map_embed_url:
            map_embed_url = profile.map_embed_url
        elif location_query:
            map_embed_url = f"https://www.google.com/maps?{urlencode({'q': location_query, 'output': 'embed'})}"

        if profile.map_url:
            map_directions_url = profile.map_url
        elif location_query:
            map_directions_url = f"https://www.google.com/maps/dir/?{urlencode({'api': '1', 'destination': location_query})}"

    return {
        "site_profile": profile,
        "canonical_url": canonical_url,
        "site_language": language,
        "map_embed_url": map_embed_url,
        "map_directions_url": map_directions_url,
        "footer_service_links": FooterLink.objects.filter(
            is_published=True, group=FooterLink.GROUP_SERVICES,
        ),
        "footer_quick_links": FooterLink.objects.filter(
            is_published=True, group=FooterLink.GROUP_QUICK,
        ),
        "footer_important_links": FooterLink.objects.filter(
            is_published=True, group=FooterLink.GROUP_IMPORTANT,
        ),
        # Reuse the staff-managed home photographs in the hero carousel used
        # across the public inner pages.
        "inner_hero_slides": (
            InnerHeroPhoto.objects.filter(is_published=True).exclude(image="")
            or HomeSlide.objects.filter(is_published=True).exclude(image="")
        ),
    }


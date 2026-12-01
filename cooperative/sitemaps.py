from django.contrib.sitemaps import Sitemap
from django.urls import reverse
from django.utils.translation import override

from .models import Gallery, NewsPost, Notice, Service


PUBLIC_LANGUAGES = ("en", "ne")


class StaticPageSitemap(Sitemap):
    priority = 0.7
    changefreq = "monthly"

    def items(self):
        page_names = (
            "home", "about", "chairman-message", "service-list", "notice-list", "news-list", "gallery-list",
            "report-list", "download-list", "calendar", "team-list", "branch-list", "contact",
        )
        return [(language, name) for language in PUBLIC_LANGUAGES for name in page_names]

    def location(self, item):
        language, name = item
        with override(language):
            return reverse(name)

    def priority(self, item):
        return 1.0 if item[1] == "home" else 0.7

    def changefreq(self, item):
        return "weekly" if item[1] in {"home", "notice-list", "news-list", "gallery-list", "calendar"} else "monthly"


class LocalizedModelSitemap(Sitemap):
    priority = 0.8
    changefreq = "monthly"
    model = None

    def items(self):
        return [
            (language, item)
            for language in PUBLIC_LANGUAGES
            for item in self.model.objects.filter(is_published=True)
        ]

    def location(self, item):
        language, record = item
        with override(language):
            return record.get_absolute_url()

    def lastmod(self, item):
        return item[1].updated_at


class ServiceSitemap(LocalizedModelSitemap):
    model = Service


class NoticeSitemap(LocalizedModelSitemap):
    model = Notice
    priority = 0.7
    changefreq = "weekly"


class NewsSitemap(LocalizedModelSitemap):
    model = NewsPost
    priority = 0.8
    changefreq = "weekly"


class GallerySitemap(LocalizedModelSitemap):
    model = Gallery
    priority = 0.7
    changefreq = "weekly"


sitemaps = {
    "pages": StaticPageSitemap,
    "services": ServiceSitemap,
    "notices": NoticeSitemap,
    "news": NewsSitemap,
    "galleries": GallerySitemap,
}

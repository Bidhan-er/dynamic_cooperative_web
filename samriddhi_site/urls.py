from django.conf import settings
from django.conf.urls.static import static
from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.contrib.sitemaps.views import sitemap
from django.urls import include, path
from cooperative import views as cooperative_views
from cooperative.sitemaps import sitemaps

admin.site.site_header = "Samriddhi Sahakari Staff Administration"
admin.site.site_title = "Samriddhi Admin"
admin.site.index_title = "Website content management"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("robots.txt", cooperative_views.robots_txt, name="robots-txt"),
    path("sitemap.xml", sitemap, {"sitemaps": sitemaps}, name="sitemap"),
]

# English uses the root URLs; reviewed Nepali content is served at /ne/ like the reference site.
urlpatterns += i18n_patterns(
    path("", include("cooperative.urls")),
    prefix_default_language=False,
)

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)


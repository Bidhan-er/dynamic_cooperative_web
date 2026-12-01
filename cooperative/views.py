from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Prefetch, Q
from django.http import HttpResponse, HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import get_language

from .forms import CallbackRequestForm, ContactMessageForm, FeedbackMessageForm
from .models import (
    Benefit,
    Branch,
    CalendarPublication,
    DownloadableFile,
    FooterLink,
    Gallery,
    GalleryPhoto,
    HomePhoto,
    HomePopup,
    HomeSection,
    HomeSlide,
    NewsCategory,
    NewsPost,
    Notice,
    OrganizationMetric,
    PageContent,
    Report,
    Service,
    ServiceSection,
    SiteSetting,
    TeamCategory,
    TeamMember,
    Testimonial,
    TickerMessage,
)


def public_queryset(model):
    return model.objects.filter(is_published=True)


def active_language():
    return (get_language() or "en").split("-")[0]


def display_text(item, field_name, fallback=""):
    if item is None:
        return fallback
    if hasattr(item, "localized"):
        return item.localized(field_name, active_language(), fallback)
    nepali_value = getattr(item, f"{field_name}_ne", "")
    if active_language() == "ne" and nepali_value:
        return nepali_value
    return getattr(item, field_name, fallback) or fallback


def page_content(key):
    return PageContent.objects.filter(key=key, is_published=True).first()


def active_home_popup():
    """Return the first staff-published home message within its display window."""
    now = timezone.now()
    return (
        HomePopup.objects.filter(is_published=True)
        .exclude(image="")
        .filter(Q(starts_at__isnull=True) | Q(starts_at__lte=now))
        .filter(Q(ends_at__isnull=True) | Q(ends_at__gt=now))
        .first()
    )


def render_public(request, template_name, *, title, description, context=None, page=None, seo_image=None):
    """Render a public page with page-specific social and search metadata."""
    if page:
        title = display_text(page, "seo_title", title)
        description = display_text(page, "seo_description", description)
        seo_image = seo_image or page.hero_image
    page_context = context or {}
    page_context.update({
        "seo_title": title,
        "seo_description": description,
        "seo_image": seo_image,
        "page_content": page,
    })
    return render(request, template_name, page_context)


def home(request):
    sections = {
        item.key: item for item in public_queryset(HomeSection)
    }
    services = public_queryset(Service)
    slides = public_queryset(HomeSlide)
    # Leadership cards use the same single, staff-managed organization profile
    # as the rest of the site.  Resolve their language once so the template
    # stays simple and the English/Nepali switch works for every field.
    profile = SiteSetting.objects.order_by("id").first()
    information_officer = public_queryset(TeamMember).filter(is_information_officer=True).first()
    published_notices = public_queryset(Notice)
    return render_public(
        request,
        "cooperative/home.html",
        title="Samriddhi Sahakari | Cooperative in Harion, Sarlahi, Nepal",
        description=(
            "Samriddhi Sahakari is a saving and credit cooperative in Harion, Sarlahi, Nepal. "
            "Find official services, notices, reports, forms, and contact information."
        ),
        context={
            # These two carousels are intentionally independent.  Staff edit
            # left-side wording in Home slides and right-side photographs in
            # Home right-side photos.
            "slides": slides,
            "photo_slides": public_queryset(HomePhoto).exclude(image=""),
            "quick_downloads": public_queryset(DownloadableFile).filter(is_quick_link=True)[:6],
            "shortcut_services": services.filter(is_featured=True)[:3],
            "services": services[:6],
            "sections": sections,
            "benefits": public_queryset(Benefit),
            "metrics": public_queryset(OrganizationMetric),
            "chairman_message_title": display_text(profile, "chairman_message_title"),
            "chairman_message": display_text(profile, "chairman_message"),
            "chairman_name": display_text(profile, "chairman_name"),
            "ceo_message_title": display_text(profile, "ceo_message_title"),
            "ceo_message": display_text(profile, "ceo_message"),
            "ceo_name": display_text(profile, "ceo_name"),
            "ceo_role": display_text(profile, "ceo_role"),
            "testimonials": public_queryset(Testimonial),
            "featured_galleries": public_queryset(Gallery).prefetch_related(
                Prefetch(
                    "photos",
                    queryset=public_queryset(GalleryPhoto),
                    to_attr="public_photos",
                )
            )[:3],
            "news": public_queryset(NewsPost)[:4],
            # The header ticker cycles every published notice. The card area
            # below remains intentionally short so the home page stays tidy.
            "ticker_messages": public_queryset(TickerMessage),
            "ticker_notices": published_notices,
            "notices": published_notices[:4],
            # This is separate from Notices: staff control the title, text,
            # optional image, and exact display time in Home pop-up messages.
            "home_popup": active_home_popup(),
            "feedback_form": FeedbackMessageForm(),
            "callback_form": CallbackRequestForm(),
            "information_officer": information_officer,
        },
    )


def about(request):
    page = page_content(PageContent.KEY_ABOUT)
    return render_public(
        request,
        "cooperative/about.html",
        title="About Samriddhi Sahakari | Harion, Sarlahi, Nepal",
        description="Learn about Samriddhi Saving & Credit Cooperative Society Ltd. in Harion, Sarlahi, Nepal.",
        context={"page": page},
        page=page,
    )


def chairman_message(request):
    page = page_content(PageContent.KEY_CHAIRMAN)
    return render_public(
        request,
        "cooperative/chairman_message.html",
        title="Chairman's Message | Samriddhi Sahakari",
        description="Read the approved chairman's message from Samriddhi Sahakari in Harion, Sarlahi.",
        context={"page": page},
        page=page,
    )


def service_list(request):
    page = page_content(PageContent.KEY_SERVICES)
    return render_public(
        request,
        "cooperative/service_list.html",
        title="Services | Samriddhi Sahakari, Harion, Sarlahi",
        description="Explore verified savings, loan, and cooperative service information from Samriddhi Sahakari.",
        context={"services": public_queryset(Service), "page": page},
        page=page,
    )


def service_detail(request, slug):
    service = get_object_or_404(public_queryset(Service), slug=slug)
    title = display_text(service, "title", "Service")
    description = display_text(service, "short_description", "Service information from Samriddhi Sahakari.")
    return render_public(
        request,
        "cooperative/service_detail.html",
        title=f"{title} | Samriddhi Sahakari",
        description=description,
        context={
            "service": service,
            "service_sections": public_queryset(ServiceSection).filter(service=service),
        },
        seo_image=service.image,
    )


def notice_list(request):
    page = page_content(PageContent.KEY_NOTICES)
    notices = Paginator(public_queryset(Notice), 10).get_page(request.GET.get("page"))
    return render_public(
        request,
        "cooperative/notice_list.html",
        title="Notices and Announcements | Samriddhi Sahakari",
        description="Read official notices and announcements published by Samriddhi Sahakari in Harion, Sarlahi.",
        context={"notices": notices, "page": page},
        page=page,
    )


def notice_detail(request, pk):
    notice = get_object_or_404(public_queryset(Notice), pk=pk)
    title = display_text(notice, "title", "Notice")
    return render_public(
        request,
        "cooperative/notice_detail.html",
        title=f"{title} | Samriddhi Sahakari",
        description=display_text(notice, "summary", "Official notice from Samriddhi Sahakari."),
        context={"notice": notice},
    )


def news_list(request):
    page = page_content(PageContent.KEY_NEWS)
    search_query = request.GET.get("q", "").strip()
    selected_category = request.GET.get("category", "").strip()
    news_queryset = public_queryset(NewsPost).select_related("category")

    if search_query:
        news_queryset = news_queryset.filter(
            Q(title__icontains=search_query)
            | Q(title_ne__icontains=search_query)
            | Q(summary__icontains=search_query)
            | Q(summary_ne__icontains=search_query)
            | Q(body__icontains=search_query)
            | Q(body_ne__icontains=search_query)
            | Q(category__name__icontains=search_query)
            | Q(category__name_ne__icontains=search_query)
        )

    if selected_category:
        news_queryset = news_queryset.filter(category__slug=selected_category)

    categories = NewsCategory.objects.filter(posts__is_published=True).distinct()
    news = Paginator(news_queryset, 12).get_page(request.GET.get("page"))
    return render_public(
        request,
        "cooperative/news_list.html",
        title="News | Samriddhi Sahakari, Harion, Sarlahi",
        description="Read news and community updates from Samriddhi Sahakari in Harion, Sarlahi, Nepal.",
        context={
            "news": news,
            "page": page,
            "categories": categories,
            "search_query": search_query,
            "selected_category": selected_category,
        },
        page=page,
    )


def news_detail(request, slug):
    news = get_object_or_404(public_queryset(NewsPost), slug=slug)
    title = display_text(news, "title", "News")
    return render_public(
        request,
        "cooperative/news_detail.html",
        title=f"{title} | Samriddhi Sahakari",
        description=display_text(news, "summary", "News from Samriddhi Sahakari."),
        context={"news": news, "article_schema": True},
        seo_image=news.featured_image,
    )


def gallery_list(request):
    galleries = public_queryset(Gallery).prefetch_related(
        Prefetch(
            "photos",
            queryset=public_queryset(GalleryPhoto),
            to_attr="public_photos",
        )
    )
    return render_public(
        request,
        "cooperative/gallery_list.html",
        title="Gallery | Samriddhi Sahakari, Harion, Sarlahi",
        description="Browse official photos, events, and activities from Samriddhi Sahakari in Harion, Sarlahi, Nepal.",
        context={"galleries": galleries},
    )


def gallery_detail(request, slug):
    gallery = get_object_or_404(public_queryset(Gallery), slug=slug)
    photos = public_queryset(GalleryPhoto).filter(gallery=gallery)
    cover_photo = photos.first()
    title = display_text(gallery, "title", "Gallery")
    return render_public(
        request,
        "cooperative/gallery_detail.html",
        title=f"{title} | Samriddhi Sahakari",
        description=display_text(gallery, "body", "Photo gallery from Samriddhi Sahakari."),
        context={"gallery": gallery, "photos": photos},
        seo_image=gallery.thumbnail or (cover_photo.image if cover_photo else None),
    )


def report_list(request):
    page = page_content(PageContent.KEY_REPORTS)
    return render_public(
        request,
        "cooperative/report_list.html",
        title="Reports | Samriddhi Sahakari",
        description="Access published reports and financial documents from Samriddhi Sahakari.",
        context={"reports": public_queryset(Report), "page": page},
        page=page,
    )


def download_list(request):
    page = page_content(PageContent.KEY_DOWNLOADS)
    return render_public(
        request,
        "cooperative/download_list.html",
        title="Downloads and Forms | Samriddhi Sahakari",
        description="Download approved forms and public documents from Samriddhi Sahakari in Harion, Sarlahi.",
        context={"downloads": public_queryset(DownloadableFile), "page": page},
        page=page,
    )


def calendar_page(request):
    page = page_content(PageContent.KEY_CALENDAR)
    calendars = public_queryset(CalendarPublication)
    current_calendar = calendars.filter(is_current=True).first() or calendars.first()
    calendar_archives = calendars.exclude(pk=current_calendar.pk) if current_calendar else calendars
    return render_public(
        request,
        "cooperative/calendar.html",
        title="Calendar | Samriddhi Sahakari, Harion, Sarlahi",
        description="View and download the official calendar published by Samriddhi Sahakari in Harion, Sarlahi.",
        context={
            "current_calendar": current_calendar,
            "calendar_archives": calendar_archives,
            "page": page,
        },
        page=page,
    )


def team_list(request):
    page = page_content(PageContent.KEY_TEAM)
    team_categories = public_queryset(TeamCategory).prefetch_related(
        Prefetch(
            "members",
            queryset=public_queryset(TeamMember),
            to_attr="public_members",
        )
    )
    team_categories = [
        category for category in team_categories if category.public_members
    ]
    return render_public(
        request,
        "cooperative/team_list.html",
        title="Board and Staff | Samriddhi Sahakari",
        description="Meet the board, supervision committee, and staff of Samriddhi Sahakari.",
        context={"team_categories": team_categories, "page": page},
        page=page,
    )


def branch_list(request):
    page = page_content(PageContent.KEY_BRANCHES)
    return render_public(
        request,
        "cooperative/branch_list.html",
        title="Service Centers | Samriddhi Sahakari, Sarlahi",
        description="Find Samriddhi Sahakari's office and service-center contact details in Harion, Sarlahi.",
        context={"branches": public_queryset(Branch), "page": page},
        page=page,
    )


def contact(request):
    page = page_content(PageContent.KEY_CONTACT)
    if request.method == "POST":
        form = ContactMessageForm(request.POST)
        if form.is_valid():
            form.save()
            thank_you = "धन्यवाद। तपाईंको सन्देश समृद्धि सहकारीमा पठाइएको छ।" if active_language() == "ne" else "Thank you. Your message has been sent to Samriddhi Sahakari."
            messages.success(request, thank_you)
            return redirect("contact")
    else:
        form = ContactMessageForm()
    return render_public(
        request,
        "cooperative/contact.html",
        title="Contact Samriddhi Sahakari | Harion, Sarlahi",
        description="Contact Samriddhi Saving & Credit Cooperative Society Ltd. in Harion, Sarlahi for general service information.",
        context={"form": form, "page": page},
        page=page,
    )


def safe_redirect(request, fallback_view="home"):
    next_url = request.POST.get("next", "")
    if url_has_allowed_host_and_scheme(next_url, {request.get_host()}, require_https=request.is_secure()):
        return redirect(next_url)
    return redirect(fallback_view)


def submit_feedback(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    form = FeedbackMessageForm(request.POST)
    if form.is_valid():
        form.save()
        text = "तपाईंको प्रतिक्रिया पठाइयो। धन्यवाद।" if active_language() == "ne" else "Your feedback has been sent. Thank you."
        messages.success(request, text)
    else:
        messages.error(request, "कृपया आवश्यक विवरण जाँच्नुहोस्।" if active_language() == "ne" else "Please check the required feedback details.")
    return safe_redirect(request)


def submit_callback_request(request):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    form = CallbackRequestForm(request.POST)
    if form.is_valid():
        form.save()
        text = "कल-ब्याक अनुरोध पठाइयो। हामी चाँडै सम्पर्क गर्नेछौँ।" if active_language() == "ne" else "Your call-back request has been sent. We will be in touch soon."
        messages.success(request, text)
    else:
        messages.error(request, "कृपया आवश्यक विवरण जाँच्नुहोस्।" if active_language() == "ne" else "Please check the required call-back details.")
    return safe_redirect(request)


def robots_txt(request):
    sitemap_url = request.build_absolute_uri(reverse("sitemap"))
    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /admin/",
        f"Sitemap: {sitemap_url}",
    ]
    return HttpResponse("\n".join(lines) + "\n", content_type="text/plain")

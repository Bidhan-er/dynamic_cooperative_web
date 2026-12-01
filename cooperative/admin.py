from django import forms
from django.contrib import admin
from django.db.models import Max
from django.utils.html import format_html
from django.utils import timezone

from .models import (
    Benefit,
    Branch,
    CallbackRequest,
    CalendarPublication,
    ContactMessage,
    DownloadableFile,
    FeedbackMessage,
    FooterLink,
    Gallery,
    GalleryPhoto,
    HomePhoto,
    InnerHeroPhoto,
    HomePopup,
    HomeSection,
    HomeSlide,
    TickerMessage,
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
)


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    list_display = ("organization_name", "locality", "region", "email", "phone")
    fieldsets = (
        ("Organization identity", {
            "fields": (
                "organization_name", "nepali_name", "tagline", "tagline_ne", "logo",
            )
        }),
        ("Contact and local search details", {
            "fields": (
                "email", "phone", "address", "address_ne", "locality", "region", "country",
                "country_code", "map_url", "map_embed_url", "latitude", "longitude", "opening_hours",
                "google_business_profile_url",
            )
        }),
        ("Organization profile — English", {
            "fields": ("introduction", "mission", "vision", "motto", "about_heading", "about_content")
        }),
        ("Organization profile — नेपाली", {
            "fields": ("introduction_ne", "mission_ne", "vision_ne", "motto_ne", "about_heading_ne", "about_content_ne")
        }),
        ("Chairman's message", {
            "description": "This is the first leadership card on the home page. Add the chairperson's name, approved message, and an optional portrait; review the Nepali text before publishing.",
            "fields": (
                "chairman_message_title", "chairman_message_title_ne", "chairman_message",
                "chairman_message_ne", "chairman_name", "chairman_name_ne", "chairman_photo",
            )
        }),
        ("Chief executive / manager message", {
            "description": "This is the second leadership card on the home page. Add the English details first, then the reviewed Nepali details below; the portrait is optional.",
            "fields": (
                "ceo_message_title", "ceo_message", "ceo_name", "ceo_role", "ceo_photo",
                "ceo_message_title_ne", "ceo_message_ne", "ceo_name_ne", "ceo_role_ne",
            )
        }),
        ("Information officer", {
            "fields": (
                "information_officer_name", "information_officer_name_ne", "information_officer_role",
                "information_officer_role_ne", "information_officer_phone",
            )
        }),
        ("Social and app links", {
            "fields": (
                "facebook_url", "instagram_url", "linkedin_url", "youtube_url",
                "play_store_url", "desktop_app_url",
            )
        }),
    )

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()


class ServiceSectionInline(admin.StackedInline):
    model = ServiceSection
    extra = 0
    fields = ("title", "title_ne", "body", "body_ne", "display_order", "is_published")


class MultipleImageInput(forms.ClearableFileInput):
    """Allow staff to choose several photo files in one file-picker action."""

    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    """Validate every image selected by a multiple-file input."""

    def clean(self, data, initial=None):
        if not data:
            return []
        single_image_clean = super().clean
        files = data if isinstance(data, (list, tuple)) else [data]
        return [single_image_clean(image, initial) for image in files]


class GalleryAdminForm(forms.ModelForm):
    upload_photos = MultipleImageField(
        label="Upload photos",
        required=False,
        widget=MultipleImageInput(attrs={"accept": "image/*"}),
        help_text="Select one or several photos at once. They will be added when you save this gallery.",
    )

    class Meta:
        model = Gallery
        fields = "__all__"


class InnerHeroPhotoAdminForm(forms.ModelForm):
    upload_photos = MultipleImageField(
        label="Upload photos",
        required=False,
        widget=MultipleImageInput(attrs={"accept": "image/*"}),
        help_text="Select one or several banner photos at once. Each one becomes a separate looping page banner slide.",
    )

    class Meta:
        model = InnerHeroPhoto
        fields = "__all__"


class HomePhotoAdminForm(forms.ModelForm):
    upload_photos = MultipleImageField(
        label="Upload photos",
        required=False,
        widget=MultipleImageInput(attrs={"accept": "image/*"}),
        help_text="Select one or several right-side home-page photos at once.",
    )

    class Meta:
        model = HomePhoto
        fields = "__all__"


class GalleryPhotoInline(admin.TabularInline):
    model = GalleryPhoto
    extra = 0
    fields = ("image", "caption", "caption_ne", "image_alt", "image_alt_ne", "display_order", "is_published")


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title", "display_order", "is_featured", "is_published", "updated_at")
    list_editable = ("display_order", "is_featured", "is_published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "title_ne", "short_description", "short_description_ne")
    inlines = (ServiceSectionInline,)
    fieldsets = (
        ("English", {"fields": ("title", "slug", "short_description", "details")}),
        ("नेपाली", {"fields": ("title_ne", "short_description_ne", "details_ne")}),
        ("Presentation", {"fields": ("icon", "image", "is_featured", "display_order", "is_published")}),
    )


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ("title", "published_at", "is_published")
    list_filter = ("is_published", "published_at")
    search_fields = ("title", "title_ne", "summary", "summary_ne", "body", "body_ne")
    date_hierarchy = "published_at"
    fieldsets = (
        ("English", {"fields": ("title", "summary", "body", "image_alt")}),
        ("नेपाली", {"fields": ("title_ne", "summary_ne", "body_ne", "image_alt_ne")}),
        ("Publishing", {
            "description": "The optional thumbnail image appears on the public notice card. The attachment is a separate downloadable document.",
            "fields": ("featured_image", "attachment", "published_at", "is_published"),
        }),
    )


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ("title", "fiscal_year", "published_at", "is_published")
    list_filter = ("is_published", "published_at")
    search_fields = ("title", "title_ne", "fiscal_year", "fiscal_year_ne")
    fieldsets = (
        ("English", {"fields": ("title", "fiscal_year")}),
        ("नेपाली", {"fields": ("title_ne", "fiscal_year_ne")}),
        ("Publishing", {"fields": ("document", "published_at", "is_published")}),
    )


@admin.register(CalendarPublication)
class CalendarPublicationAdmin(admin.ModelAdmin):
    list_display = ("title", "period_label", "published_at", "is_current", "is_published")
    list_filter = ("is_published", "is_current", "published_at")
    search_fields = ("title", "title_ne", "period_label", "period_label_ne", "summary", "summary_ne")
    date_hierarchy = "published_at"
    fieldsets = (
        ("English", {"fields": ("title", "period_label", "summary")}),
        ("नेपाली", {"fields": ("title_ne", "period_label_ne", "summary_ne")}),
        ("Publishing", {"fields": ("document", "published_at", "is_current", "is_published")}),
    )


@admin.register(DownloadableFile)
class DownloadableFileAdmin(admin.ModelAdmin):
    list_display = ("title", "display_order", "is_quick_link", "is_published", "updated_at")
    list_editable = ("display_order", "is_quick_link", "is_published")
    search_fields = ("title", "title_ne", "description", "description_ne")
    fieldsets = (
        ("English", {"fields": ("title", "description")}),
        ("नेपाली", {"fields": ("title_ne", "description_ne")}),
        ("Document placement", {"fields": ("document", "is_quick_link", "display_order", "is_published")}),
    )


@admin.register(TeamCategory)
class TeamCategoryAdmin(admin.ModelAdmin):
    list_display = ("title", "title_ne", "display_order", "is_published")
    list_editable = ("display_order", "is_published")
    search_fields = ("title", "title_ne")
    fieldsets = (
        ("English", {"fields": ("title",)}),
        ("नेपाली", {"fields": ("title_ne",)}),
        ("Display", {"fields": ("display_order", "is_published")}),
    )


@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "category", "display_order", "is_information_officer", "is_published")
    list_filter = ("category", "is_information_officer", "is_published")
    list_editable = ("display_order", "is_information_officer", "is_published")
    search_fields = ("name", "name_ne", "role", "role_ne")
    fieldsets = (
        ("English", {"fields": ("name", "role", "biography")}),
        ("नेपाली", {"fields": ("name_ne", "role_ne", "biography_ne")}),
        ("Category and presentation", {"fields": ("category", "photo", "phone", "is_information_officer", "display_order", "is_published")}),
    )


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ("name", "kind", "address", "phone", "display_order", "is_published")
    list_filter = ("kind", "is_published")
    list_editable = ("display_order", "is_published")
    search_fields = ("name", "name_ne", "address", "address_ne")
    fieldsets = (
        ("English", {"fields": ("name", "address")}),
        ("नेपाली", {"fields": ("name_ne", "address_ne")}),
        ("Contact and presentation", {"fields": ("kind", "phone", "email", "map_url", "opening_hours", "photo", "display_order", "is_published")}),
    )


@admin.register(HomeSlide)
class HomeSlideAdmin(admin.ModelAdmin):
    list_display = ("title", "display_order", "is_published", "updated_at")
    list_editable = ("display_order", "is_published")
    search_fields = ("title", "title_ne", "subtitle", "subtitle_ne")
    readonly_fields = ("image_preview",)
    fieldsets = (
        ("English", {"fields": ("title", "subtitle", "button_label", "image_alt")}),
        ("नेपाली", {"fields": ("title_ne", "subtitle_ne", "button_label_ne", "image_alt_ne")}),
        ("Left-side home highlight", {
            "description": (
                "Only title, summary, and button appear in the left green home-page highlight carousel. "
                "Use Home right-side photos separately for the photographs on the right."
            ),
            "fields": ("button_url", "display_order", "is_published"),
        }),
    )

    @admin.display(description="Current right-side photo")
    def image_preview(self, obj):
        if not obj or not obj.image:
            return "No photo selected — the Samriddhi seal will be shown."
        return format_html(
            '<img src="{}" alt="{}" style="max-width: 360px; max-height: 190px; '
            'object-fit: cover; border: 1px solid #d8d8d8; border-radius: 6px;">',
            obj.image.url,
            obj.image_alt or obj.title,
        )

    @admin.display(description="Photo")
    def photo_thumbnail(self, obj):
        if not obj.image:
            return "Default seal"
        return format_html(
            '<img src="{}" alt="" style="width: 72px; height: 46px; object-fit: cover; '
            'border-radius: 4px;">',
            obj.image.url,
        )


@admin.register(HomePhoto)
class HomePhotoAdmin(admin.ModelAdmin):
    form = HomePhotoAdminForm
    list_display = ("photo_thumbnail", "title", "display_order", "is_published", "updated_at")
    list_editable = ("display_order", "is_published")
    search_fields = ("title", "title_ne", "image_alt", "image_alt_ne")
    readonly_fields = ("image_preview",)
    fieldsets = (
        ("Photo and caption", {
            "fields": ("image", "image_preview", "title", "image_alt"),
            "description": "These photos appear only in the right-hand home-page photo carousel; they never create or change a left-side highlight.",
        }),
        ("नेपाली", {"fields": ("title_ne", "image_alt_ne")} ),
        ("Bulk upload and publishing", {
            "fields": ("upload_photos", "display_order", "is_published"),
            "description": "Select multiple photos at once. Every photo becomes its own right-side carousel item.",
        }),
    )

    def save_model(self, request, obj, form, change):
        uploaded_photos = form.cleaned_data.get("upload_photos", [])
        if uploaded_photos and not obj.image:
            obj.image = uploaded_photos[0]
            uploaded_photos = uploaded_photos[1:]
        super().save_model(request, obj, form, change)
        if not uploaded_photos:
            return
        latest_order = HomePhoto.objects.aggregate(latest=Max("display_order"))["latest"]
        next_order = (latest_order or 0) + 1
        for image in uploaded_photos:
            HomePhoto.objects.create(image=image, display_order=next_order, is_published=obj.is_published)
            next_order += 1

    @admin.display(description="Photo")
    def photo_thumbnail(self, obj):
        if not obj.image:
            return "No photo"
        return format_html('<img src="{}" alt="" style="width: 90px; height: 56px; object-fit: cover; border-radius: 5px;">', obj.image.url)

    @admin.display(description="Current right-side photo")
    def image_preview(self, obj):
        if not obj or not obj.image:
            return "No photo selected yet."
        return format_html('<img src="{}" alt="{}" style="max-width: 430px; max-height: 220px; object-fit: cover; border-radius: 8px;">', obj.image.url, obj.image_alt or obj.title)


@admin.register(InnerHeroPhoto)
class InnerHeroPhotoAdmin(admin.ModelAdmin):
    form = InnerHeroPhotoAdminForm
    list_display = ("photo_thumbnail", "image_alt", "display_order", "is_published", "updated_at")
    list_editable = ("display_order", "is_published")
    readonly_fields = ("image_preview",)
    fieldsets = (
        ("Page banner photo", {
            "fields": ("image", "image_alt", "image_preview"),
            "description": "Use one landscape photo, or choose several photos below to create a looping banner carousel for Reports, Notices, Chairman's Message, and other public pages.",
        }),
        ("Bulk upload and publishing", {
            "fields": ("upload_photos", "display_order", "is_published"),
            "description": "Select multiple photos at once. Every selected photo becomes a published carousel slide automatically.",
        }),
    )

    def save_model(self, request, obj, form, change):
        uploaded_photos = form.cleaned_data.get("upload_photos", [])
        if uploaded_photos and not obj.image:
            obj.image = uploaded_photos[0]
            uploaded_photos = uploaded_photos[1:]
        super().save_model(request, obj, form, change)

        if not uploaded_photos:
            return
        latest_order = InnerHeroPhoto.objects.aggregate(latest=Max("display_order"))["latest"]
        next_order = (latest_order or 0) + 1
        for image in uploaded_photos:
            InnerHeroPhoto.objects.create(
                image=image,
                image_alt="",
                display_order=next_order,
                is_published=obj.is_published,
            )
            next_order += 1

    @admin.display(description="Photo")
    def photo_thumbnail(self, obj):
        if not obj.image:
            return "No photo"
        return format_html(
            '<img src="{}" alt="" style="width: 90px; height: 56px; object-fit: cover; border-radius: 5px;">',
            obj.image.url,
        )

    @admin.display(description="Current photo")
    def image_preview(self, obj):
        if not obj or not obj.image:
            return "No photo selected yet."
        return format_html(
            '<img src="{}" alt="{}" style="max-width: 430px; max-height: 220px; object-fit: cover; border-radius: 8px;">',
            obj.image.url,
            obj.image_alt,
        )


@admin.register(TickerMessage)
class TickerMessageAdmin(admin.ModelAdmin):
    list_display = ("message", "display_order", "is_published", "updated_at")
    list_editable = ("display_order", "is_published")
    search_fields = ("message", "message_ne")
    fieldsets = (
        ("English", {"fields": ("message",)}),
        ("नेपाली", {"fields": ("message_ne",)}),
        ("Show in the green home-page information bar", {
            "description": (
                "Write only a short important update. Every published message rotates in the bar "
                "and is numbered automatically on the customer website."
            ),
            "fields": ("display_order", "is_published"),
        }),
    )


@admin.register(HomePopup)
class HomePopupAdmin(admin.ModelAdmin):
    list_display = ("title", "starts_at", "ends_at", "display_order", "is_published", "visible_now")
    list_editable = ("display_order", "is_published")
    list_filter = ("is_published", "starts_at", "ends_at")
    search_fields = ("title", "title_ne", "message", "message_ne")
    fieldsets = (
        ("Notice heading", {
            "fields": ("title",),
            "description": "The heading defaults to Notice. Change it only when a different heading is needed.",
        }),
        (
            "Notice photo and publishing",
            {
                "fields": ("image", "starts_at", "ends_at", "display_order", "is_published"),
                "description": (
                    "Upload the notice photo. A published alert with a photo opens whenever a visitor loads or refreshes the customer home page. "
                    "Choose Hide after to stop it automatically; leave a time blank when it should start immediately or be hidden manually."
                ),
            },
        ),
    )

    @admin.display(boolean=True, description="Visible now")
    def visible_now(self, obj):
        now = timezone.now()
        return (
            obj.is_published
            and (obj.starts_at is None or obj.starts_at <= now)
            and (obj.ends_at is None or obj.ends_at > now)
        )


@admin.register(Gallery)
class GalleryAdmin(admin.ModelAdmin):
    form = GalleryAdminForm
    inlines = (GalleryPhotoInline,)
    list_display = ("title", "photo_count", "display_order", "is_published", "updated_at")
    list_editable = ("display_order", "is_published")
    list_filter = ("is_published",)
    search_fields = ("title", "title_ne", "body", "body_ne")
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        ("English", {"fields": ("title", "slug", "body")} ),
        ("नेपाली", {"fields": ("title_ne", "body_ne")} ),
        (
            "Album thumbnail",
            {
                "fields": ("thumbnail", "thumbnail_alt", "thumbnail_alt_ne"),
                "description": (
                    "Choose an optional separate image for the public gallery card. "
                    "When it is empty, the first published gallery photo is used instead."
                ),
            },
        ),
        (
            "Public gallery photos",
            {
                "fields": ("upload_photos", "display_order", "is_published"),
                "description": (
                    "Choose multiple photos in one file-picker action. Published photos appear on the public gallery after this gallery is saved. "
                    "Use the photo rows below to edit captions, alternative text, order, or individual visibility."
                ),
            },
        ),
    )

    @admin.display(description="Photos")
    def photo_count(self, obj):
        return obj.photos.count()

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        uploaded_photos = form.cleaned_data.get("upload_photos", [])
        if not uploaded_photos:
            return
        latest_order = obj.photos.aggregate(latest=Max("display_order"))["latest"]
        next_order = 0 if latest_order is None else latest_order + 1
        for image in uploaded_photos:
            GalleryPhoto.objects.create(gallery=obj, image=image, display_order=next_order)
            next_order += 1


@admin.register(HomeSection)
class HomeSectionAdmin(admin.ModelAdmin):
    list_display = ("key", "heading", "is_published")
    list_editable = ("is_published",)
    search_fields = ("heading", "heading_ne", "body", "body_ne")
    fieldsets = (
        ("Section", {
            "description": "The Organizational profile record controls the green Our Numbers heading and introduction on the home page. Other records control their matching public sections.",
            "fields": ("key", "image", "button_url", "is_published"),
        }),
        ("English", {"fields": ("eyebrow", "heading", "body", "button_label")}),
        ("नेपाली", {"fields": ("eyebrow_ne", "heading_ne", "body_ne", "button_label_ne")}),
    )


@admin.register(PageContent)
class PageContentAdmin(admin.ModelAdmin):
    list_display = ("key", "heading", "is_published")
    list_editable = ("is_published",)
    search_fields = ("heading", "heading_ne", "introduction", "introduction_ne")
    fieldsets = (
        ("Page", {"fields": ("key", "hero_image", "is_published")}),
        ("English page copy and SEO", {"fields": ("eyebrow", "heading", "introduction", "body", "seo_title", "seo_description")}),
        ("नेपाली page copy and SEO", {"fields": ("eyebrow_ne", "heading_ne", "introduction_ne", "body_ne", "seo_title_ne", "seo_description_ne")}),
    )


@admin.register(Benefit)
class BenefitAdmin(admin.ModelAdmin):
    list_display = ("title", "display_order", "is_published")
    list_editable = ("display_order", "is_published")
    search_fields = ("title", "title_ne", "description", "description_ne")


@admin.register(OrganizationMetric)
class OrganizationMetricAdmin(admin.ModelAdmin):
    list_display = ("label", "value", "display_order", "is_published")
    list_editable = ("value", "display_order", "is_published")
    search_fields = ("label", "label_ne", "value")
    fieldsets = (
        ("Our Numbers card", {
            "description": "A published card appears in the green Our Numbers section on the home page. Enter only an approved, verified figure. Plain digits such as 1,250 count up on screen; other approved formats stay static.",
            "fields": ("value", "label", "note", "display_order", "is_published"),
        }),
        ("नेपाली", {
            "description": "Optional reviewed Nepali wording shown when visitors choose नेपाली.",
            "fields": ("label_ne", "note_ne"),
        }),
    )


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    list_display = ("name", "role", "display_order", "is_published")
    list_editable = ("display_order", "is_published")
    search_fields = ("name", "name_ne", "quote", "quote_ne")


@admin.register(NewsPost)
class NewsPostAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "published_at", "is_featured", "is_published")
    list_filter = ("category", "is_featured", "is_published", "published_at")
    list_editable = ("is_featured", "is_published")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "title_ne", "summary", "summary_ne", "body", "body_ne")
    date_hierarchy = "published_at"
    fieldsets = (
        ("English", {"fields": ("title", "slug", "summary", "body", "image_alt")}),
        ("नेपाली", {"fields": ("title_ne", "summary_ne", "body_ne", "image_alt_ne")}),
        ("Publishing", {"fields": ("featured_image", "category", "published_at", "is_featured", "is_published")}),
    )


@admin.register(NewsCategory)
class NewsCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "slug", "display_order")
    list_editable = ("display_order",)
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "name_ne")
    fieldsets = (
        ("English", {"fields": ("name", "slug", "display_order")}),
        ("नेपाली", {"fields": ("name_ne",)}),
    )


@admin.register(FooterLink)
class FooterLinkAdmin(admin.ModelAdmin):
    list_display = ("label", "group", "display_order", "open_in_new_tab", "is_published")
    list_filter = ("group", "open_in_new_tab", "is_published")
    list_editable = ("display_order", "open_in_new_tab", "is_published")
    search_fields = ("label", "label_ne", "url")


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "purpose", "submitted_at", "resolved")
    list_filter = ("resolved", "submitted_at")
    list_editable = ("resolved",)
    search_fields = ("name", "phone", "email", "purpose", "message")
    readonly_fields = ("name", "phone", "email", "purpose", "message", "submitted_at")

    def has_add_permission(self, request):
        return False


@admin.register(FeedbackMessage)
class FeedbackMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "email", "submitted_at", "resolved")
    list_filter = ("resolved", "submitted_at")
    list_editable = ("resolved",)
    search_fields = ("name", "phone", "email", "message")
    readonly_fields = ("name", "phone", "email", "message", "submitted_at")

    def has_add_permission(self, request):
        return False


@admin.register(CallbackRequest)
class CallbackRequestAdmin(admin.ModelAdmin):
    list_display = ("name", "phone", "purpose", "submitted_at", "resolved")
    list_filter = ("resolved", "submitted_at")
    list_editable = ("resolved",)
    search_fields = ("name", "phone", "purpose")
    readonly_fields = ("name", "phone", "purpose", "submitted_at")

    def has_add_permission(self, request):
        return False

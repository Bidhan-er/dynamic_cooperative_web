from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse


DOCUMENT_VALIDATOR = FileExtensionValidator(
    allowed_extensions=["pdf", "doc", "docx", "xls", "xlsx"],
    message="Upload a PDF, Word, or Excel document.",
)

PDF_VALIDATOR = FileExtensionValidator(
    allowed_extensions=["pdf"],
    message="Upload a PDF document.",
)


class TranslatableModel(models.Model):
    """Small helper for CMS records that have English and Nepali fields."""

    class Meta:
        abstract = True

    def localized(self, field_name, language="en", fallback=""):
        """Prefer the requested language, then safely show the available version."""
        nepali_field = "nepali_name" if field_name == "organization_name" else f"{field_name}_ne"
        english_value = getattr(self, field_name, "")
        nepali_value = getattr(self, nepali_field, "")
        if language == "ne":
            if nepali_value:
                return nepali_value
            return english_value or fallback
        # Staff sometimes publish the official Nepali wording first.  Do not
        # hide that approved content simply because the visitor uses English.
        return english_value or nepali_value or fallback


class SiteSetting(TranslatableModel):
    """Single editable organization profile used across the public website."""
    organization_name = models.CharField(max_length=180, default="Samriddhi Sahakari")
    nepali_name = models.CharField(max_length=255, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=50)
    address = models.CharField(max_length=255)
    address_ne = models.CharField(max_length=255, blank=True)
    locality = models.CharField(max_length=100, default="Harion")
    region = models.CharField(max_length=100, default="Sarlahi")
    country = models.CharField(max_length=100, default="Nepal")
    country_code = models.CharField(max_length=2, default="NP")
    map_url = models.URLField(blank=True, help_text="Optional public Google Maps link used for directions.")
    map_embed_url = models.URLField(
        blank=True,
        help_text="Optional exact Google Maps Embed URL. In Google Maps, use Share → Embed a map and paste only the iframe src URL.",
    )
    latitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, blank=True, null=True)
    opening_hours = models.CharField(max_length=255, blank=True, help_text="For example: Sun–Fri 10:00–16:00")
    introduction = models.TextField(blank=True)
    introduction_ne = models.TextField(blank=True)
    mission = models.TextField(blank=True)
    mission_ne = models.TextField(blank=True)
    vision = models.TextField(blank=True)
    vision_ne = models.TextField(blank=True)
    tagline = models.CharField(max_length=255, blank=True)
    tagline_ne = models.CharField(max_length=255, blank=True)
    motto = models.TextField(blank=True)
    motto_ne = models.TextField(blank=True)
    about_heading = models.CharField(max_length=255, blank=True)
    about_heading_ne = models.CharField(max_length=255, blank=True)
    about_content = models.TextField(blank=True)
    about_content_ne = models.TextField(blank=True)
    chairman_message_title = models.CharField(max_length=255, blank=True)
    chairman_message_title_ne = models.CharField(max_length=255, blank=True)
    chairman_message = models.TextField(blank=True)
    chairman_message_ne = models.TextField(blank=True)
    chairman_name = models.CharField(max_length=150, blank=True)
    chairman_name_ne = models.CharField(max_length=150, blank=True)
    chairman_photo = models.ImageField(upload_to="profile/", blank=True)
    ceo_message_title = models.CharField("Message heading (English)", max_length=255, blank=True)
    ceo_message_title_ne = models.CharField("Message heading (Nepali)", max_length=255, blank=True)
    ceo_message = models.TextField("Message (English)", blank=True)
    ceo_message_ne = models.TextField("Message (Nepali)", blank=True)
    ceo_name = models.CharField("Name (English)", max_length=150, blank=True)
    ceo_name_ne = models.CharField("Name (Nepali)", max_length=150, blank=True)
    ceo_role = models.CharField("Post / role (English)", max_length=150, blank=True)
    ceo_role_ne = models.CharField("Post / role (Nepali)", max_length=150, blank=True)
    ceo_photo = models.ImageField("Photo", upload_to="profile/", blank=True)
    information_officer_name = models.CharField(max_length=150, blank=True)
    information_officer_name_ne = models.CharField(max_length=150, blank=True)
    information_officer_role = models.CharField(max_length=150, blank=True)
    information_officer_role_ne = models.CharField(max_length=150, blank=True)
    information_officer_phone = models.CharField(max_length=50, blank=True)
    facebook_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    play_store_url = models.URLField(blank=True)
    desktop_app_url = models.URLField(
        blank=True,
        help_text="Optional direct Desktop App link. If left empty, the public Desktop App button opens the contact page.",
    )
    google_business_profile_url = models.URLField(blank=True)
    logo = models.ImageField(upload_to="branding/", blank=True, null=True)

    class Meta:
        verbose_name = "Organization profile"
        verbose_name_plural = "Organization profile"

    def __str__(self):
        return self.organization_name


class PublishedModel(models.Model):
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Service(PublishedModel, TranslatableModel):
    title = models.CharField(max_length=120)
    title_ne = models.CharField(max_length=120, blank=True)
    slug = models.SlugField(unique=True)
    short_description = models.CharField(max_length=250)
    short_description_ne = models.CharField(max_length=250, blank=True)
    details = models.TextField(blank=True)
    details_ne = models.TextField(blank=True)
    icon = models.CharField(max_length=32, default="✦", help_text="A single symbol shown on the service card.")
    image = models.ImageField(upload_to="services/%Y/%m/", blank=True)
    is_featured = models.BooleanField(default=True, help_text="Show this service in the home-page shortcuts.")
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "title")

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("service-detail", kwargs={"slug": self.slug})


class ServiceSection(PublishedModel, TranslatableModel):
    """Editable product, eligibility, feature, or provider blocks for a service page."""

    service = models.ForeignKey(Service, on_delete=models.CASCADE, related_name="sections")
    title = models.CharField(max_length=180)
    title_ne = models.CharField(max_length=180, blank=True)
    body = models.TextField(blank=True, help_text="Plain text; use separate records for separate product sections.")
    body_ne = models.TextField(blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "title")
        verbose_name = "Service detail section"
        verbose_name_plural = "Service detail sections"

    def __str__(self):
        return f"{self.service}: {self.title}"


class Notice(PublishedModel, TranslatableModel):
    title = models.CharField(max_length=200)
    title_ne = models.CharField(max_length=200, blank=True)
    summary = models.TextField(blank=True)
    summary_ne = models.TextField(blank=True)
    body = models.TextField(blank=True, help_text="Optional full notice text. Plain text only.")
    body_ne = models.TextField(blank=True, help_text="Optional Nepali full notice text. Plain text only.")
    featured_image = models.ImageField(
        upload_to="notices/%Y/%m/",
        blank=True,
        help_text="Optional card thumbnail shown with this notice on the public website.",
    )
    image_alt = models.CharField(max_length=180, blank=True)
    image_alt_ne = models.CharField(max_length=180, blank=True)
    attachment = models.FileField(upload_to="notices/%Y/%m/", validators=[DOCUMENT_VALIDATOR], blank=True)
    published_at = models.DateField()
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ("-published_at", "-created_at")

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("notice-detail", kwargs={"pk": self.pk})


class Report(PublishedModel, TranslatableModel):
    title = models.CharField(max_length=200)
    title_ne = models.CharField(max_length=200, blank=True)
    fiscal_year = models.CharField(max_length=40, help_text="For example: 2082/83")
    fiscal_year_ne = models.CharField(max_length=40, blank=True)
    document = models.FileField(upload_to="reports/%Y/%m/", validators=[DOCUMENT_VALIDATOR])
    published_at = models.DateField()

    class Meta:
        ordering = ("-published_at", "title")

    def __str__(self):
        return f"{self.title} ({self.fiscal_year})"


class CalendarPublication(PublishedModel, TranslatableModel):
    """A staff-managed public PDF calendar, with an optional archive."""

    title = models.CharField(max_length=200)
    title_ne = models.CharField(max_length=200, blank=True)
    period_label = models.CharField(max_length=80, help_text="For example: 2083/84 or Kartik 2083")
    period_label_ne = models.CharField(max_length=80, blank=True)
    summary = models.TextField(blank=True)
    summary_ne = models.TextField(blank=True)
    document = models.FileField(upload_to="calendars/%Y/%m/", validators=[PDF_VALIDATOR])
    published_at = models.DateField()
    is_current = models.BooleanField(
        default=False,
        help_text="Show this as the current calendar. Saving a published current calendar replaces the previous one.",
    )

    class Meta:
        ordering = ("-is_current", "-published_at", "-created_at")
        verbose_name = "Calendar publication"
        verbose_name_plural = "Calendar publications"

    def __str__(self):
        return f"{self.title} ({self.period_label})"

    def save(self, *args, **kwargs):
        # Staff can stage a future calendar privately. Once it is published as
        # current, the existing public current calendar is moved to the archive.
        if self.is_current and self.is_published:
            type(self).objects.filter(is_current=True, is_published=True).exclude(pk=self.pk).update(is_current=False)
        super().save(*args, **kwargs)


class DownloadableFile(PublishedModel, TranslatableModel):
    title = models.CharField(max_length=200)
    title_ne = models.CharField(max_length=200, blank=True)
    description = models.CharField(max_length=255, blank=True)
    description_ne = models.CharField(max_length=255, blank=True)
    document = models.FileField(upload_to="downloads/%Y/%m/", validators=[DOCUMENT_VALIDATOR])
    is_quick_link = models.BooleanField(default=False, help_text="Show this document in the home-page quick forms list.")
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "title")

    def __str__(self):
        return self.title


class TeamCategory(PublishedModel, TranslatableModel):
    """An editable public grouping for directors, officers, and staff."""

    title = models.CharField(max_length=150)
    title_ne = models.CharField(max_length=150, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "title")
        verbose_name = "Team category"
        verbose_name_plural = "Team categories"

    def __str__(self):
        return self.title


class TeamMember(PublishedModel, TranslatableModel):
    name = models.CharField(max_length=150)
    name_ne = models.CharField(max_length=150, blank=True)
    role = models.CharField(max_length=150, blank=True)
    role_ne = models.CharField(max_length=150, blank=True)
    category = models.ForeignKey(TeamCategory, on_delete=models.PROTECT, related_name="members")
    photo = models.ImageField(upload_to="team/%Y/%m/", blank=True)
    biography = models.TextField(blank=True)
    biography_ne = models.TextField(blank=True)
    phone = models.CharField(max_length=50, blank=True)
    is_information_officer = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("category__display_order", "display_order", "name")

    def __str__(self):
        return f"{self.name} — {self.role}" if self.role else self.name


class Branch(PublishedModel, TranslatableModel):
    KIND_OFFICE = "office"
    KIND_SERVICE_CENTER = "service-center"
    KIND_CHOICES = [
        (KIND_OFFICE, "Corporate / Central Office"),
        (KIND_SERVICE_CENTER, "Service Center"),
    ]
    name = models.CharField(max_length=150)
    name_ne = models.CharField(max_length=150, blank=True)
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default=KIND_OFFICE)
    address = models.CharField(max_length=255)
    address_ne = models.CharField(max_length=255, blank=True)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    map_url = models.URLField(blank=True)
    opening_hours = models.CharField(max_length=255, blank=True)
    photo = models.ImageField(upload_to="branches/%Y/%m/", blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name_plural = "Branches"
        ordering = ("display_order", "name")

    def __str__(self):
        return self.name


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=50)
    email = models.EmailField(blank=True)
    purpose = models.CharField(max_length=160)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ("resolved", "-submitted_at")
        verbose_name = "Contact message"
        verbose_name_plural = "Contact messages"

    def __str__(self):
        return f"{self.name}: {self.purpose}"


class HomeSlide(PublishedModel, TranslatableModel):
    """The editable slide deck at the top of the public home page."""

    title = models.CharField(max_length=255)
    title_ne = models.CharField(max_length=255, blank=True)
    subtitle = models.TextField(blank=True)
    subtitle_ne = models.TextField(blank=True)
    button_label = models.CharField(max_length=80, blank=True)
    button_label_ne = models.CharField(max_length=80, blank=True)
    button_url = models.CharField(max_length=255, blank=True, help_text="A local path such as /services/ or a full https:// URL.")
    image = models.ImageField(upload_to="slides/%Y/%m/", blank=True)
    image_alt = models.CharField(max_length=180, blank=True)
    image_alt_ne = models.CharField(max_length=180, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "title")
        verbose_name = "Home slide"
        verbose_name_plural = "Home slides"

    def __str__(self):
        return self.title


class HomePhoto(PublishedModel, TranslatableModel):
    """Independent right-side photo carousel for the public home page."""

    title = models.CharField(max_length=180, blank=True)
    title_ne = models.CharField(max_length=180, blank=True)
    image = models.ImageField(upload_to="home-photos/%Y/%m/", blank=True)
    image_alt = models.CharField(max_length=180, blank=True)
    image_alt_ne = models.CharField(max_length=180, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "created_at")
        verbose_name = "Home right-side photo"
        verbose_name_plural = "Home right-side photos"

    def __str__(self):
        return self.title or f"Home photo {self.pk}"


class InnerHeroPhoto(PublishedModel):
    """A staff-managed photograph for the looping banner on public inner pages."""

    image = models.ImageField(upload_to="inner-hero/%Y/%m/", blank=True)
    image_alt = models.CharField(max_length=180, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "created_at")
        verbose_name = "Page hero photo"
        verbose_name_plural = "Page hero photos"

    def __str__(self):
        return self.image_alt or f"Page hero photo {self.pk or 'new'}"


class TickerMessage(PublishedModel, TranslatableModel):
    """Short staff announcements that rotate in the home-page information rail."""

    message = models.CharField(max_length=280)
    message_ne = models.CharField(max_length=280, blank=True)
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Lower numbers appear first in the scrolling home-page bar.",
    )

    class Meta:
        ordering = ("display_order", "created_at")
        verbose_name = "Ticker message"
        verbose_name_plural = "Ticker messages"

    def __str__(self):
        return self.message


class HomePopup(PublishedModel, TranslatableModel):
    """A staff-scheduled notice alert shown when visitors open the home page."""

    title = models.CharField("Title", max_length=220, blank=True, default="Notice")
    title_ne = models.CharField(max_length=220, blank=True)
    message = models.TextField(blank=True)
    message_ne = models.TextField(blank=True)
    image = models.ImageField(upload_to="popups/%Y/%m/", blank=True)
    image_alt = models.CharField(max_length=180, blank=True)
    image_alt_ne = models.CharField(max_length=180, blank=True)
    starts_at = models.DateTimeField(
        "Show from",
        blank=True,
        null=True,
        help_text="Leave blank to show the message immediately after it is published.",
    )
    ends_at = models.DateTimeField(
        "Hide after",
        blank=True,
        null=True,
        help_text="Set the date and time when this message should stop appearing. Leave blank to hide it manually.",
    )
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="If several messages are active, the lowest number is shown first.",
    )

    class Meta:
        ordering = ("display_order", "-created_at")
        verbose_name = "Notice alert"
        verbose_name_plural = "Notice alerts"

    def clean(self):
        super().clean()
        if self.starts_at and self.ends_at and self.ends_at <= self.starts_at:
            raise ValidationError({"ends_at": "The hide time must be later than the show time."})

    def __str__(self):
        return self.title or "Untitled notice alert"


class Gallery(PublishedModel, TranslatableModel):
    """A staff-managed public photo gallery or event album."""

    title = models.CharField(max_length=220)
    title_ne = models.CharField(max_length=220, blank=True)
    slug = models.SlugField(unique=True)
    body = models.TextField(blank=True)
    body_ne = models.TextField(blank=True)
    thumbnail = models.ImageField(
        upload_to="gallery-thumbnails/%Y/%m/",
        blank=True,
        help_text=(
            "Optional separate image used as the public album thumbnail. "
            "If blank, the first published gallery photo is used."
        ),
    )
    thumbnail_alt = models.CharField(max_length=180, blank=True)
    thumbnail_alt_ne = models.CharField(max_length=180, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "-created_at")
        verbose_name = "Gallery"
        verbose_name_plural = "Galleries"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("gallery-detail", kwargs={"slug": self.slug})


class GalleryPhoto(PublishedModel, TranslatableModel):
    """One photograph within a gallery, with optional bilingual caption text."""

    gallery = models.ForeignKey(Gallery, on_delete=models.CASCADE, related_name="photos")
    image = models.ImageField(upload_to="galleries/%Y/%m/")
    caption = models.CharField(max_length=220, blank=True)
    caption_ne = models.CharField(max_length=220, blank=True)
    image_alt = models.CharField(max_length=180, blank=True)
    image_alt_ne = models.CharField(max_length=180, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "created_at")
        verbose_name = "Gallery photo"
        verbose_name_plural = "Gallery photos"

    def __str__(self):
        return f"{self.gallery}: {self.caption or 'Photo'}"


class HomeSection(PublishedModel, TranslatableModel):
    """Heading and introduction copy for the reusable home-page sections."""

    KEY_ABOUT = "about"
    KEY_BENEFITS = "benefits"
    KEY_METRICS = "metrics"
    KEY_FEEDBACK = "feedback"
    KEY_SERVICES = "services"
    KEY_TESTIMONIALS = "testimonials"
    KEY_NEWS = "news"
    KEY_NOTICES = "notices"
    KEY_CALLBACK = "callback"
    KEY_CHOICES = [
        (KEY_ABOUT, "About section"),
        (KEY_BENEFITS, "Benefits section"),
        (KEY_METRICS, "Organization metrics section"),
        (KEY_FEEDBACK, "Feedback section"),
        (KEY_SERVICES, "Services section"),
        (KEY_TESTIMONIALS, "Testimonials section"),
        (KEY_NEWS, "News section"),
        (KEY_NOTICES, "Notices section"),
        (KEY_CALLBACK, "Call-back section"),
    ]
    key = models.CharField(max_length=30, choices=KEY_CHOICES, unique=True)
    eyebrow = models.CharField(max_length=100, blank=True)
    eyebrow_ne = models.CharField(max_length=100, blank=True)
    heading = models.CharField(max_length=255)
    heading_ne = models.CharField(max_length=255, blank=True)
    body = models.TextField(blank=True)
    body_ne = models.TextField(blank=True)
    image = models.ImageField(upload_to="sections/%Y/%m/", blank=True)
    button_label = models.CharField(max_length=80, blank=True)
    button_label_ne = models.CharField(max_length=80, blank=True)
    button_url = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ("key",)
        verbose_name = "Home-page section"
        verbose_name_plural = "Home-page sections"

    def __str__(self):
        return self.get_key_display()


class PageContent(PublishedModel, TranslatableModel):
    """Editable headings, introductions, and SEO copy for public index pages."""

    KEY_ABOUT = "about"
    KEY_CHAIRMAN = "chairman"
    KEY_SERVICES = "services"
    KEY_REPORTS = "reports"
    KEY_DOWNLOADS = "downloads"
    KEY_CALENDAR = "calendar"
    KEY_NEWS = "news"
    KEY_NOTICES = "notices"
    KEY_TEAM = "team"
    KEY_BRANCHES = "branches"
    KEY_CONTACT = "contact"
    KEY_CHOICES = [
        (KEY_ABOUT, "About"),
        (KEY_CHAIRMAN, "Chairman's message"),
        (KEY_SERVICES, "Services"),
        (KEY_REPORTS, "Reports"),
        (KEY_DOWNLOADS, "Downloads"),
        (KEY_CALENDAR, "Calendar"),
        (KEY_NEWS, "News"),
        (KEY_NOTICES, "Notices"),
        (KEY_TEAM, "Team"),
        (KEY_BRANCHES, "Service centers"),
        (KEY_CONTACT, "Contact"),
    ]
    key = models.CharField(max_length=30, choices=KEY_CHOICES, unique=True)
    eyebrow = models.CharField(max_length=100, blank=True)
    eyebrow_ne = models.CharField(max_length=100, blank=True)
    heading = models.CharField(max_length=255)
    heading_ne = models.CharField(max_length=255, blank=True)
    introduction = models.TextField(blank=True)
    introduction_ne = models.TextField(blank=True)
    body = models.TextField(blank=True)
    body_ne = models.TextField(blank=True)
    seo_title = models.CharField(max_length=255, blank=True)
    seo_title_ne = models.CharField(max_length=255, blank=True)
    seo_description = models.CharField(max_length=320, blank=True)
    seo_description_ne = models.CharField(max_length=320, blank=True)
    hero_image = models.ImageField(upload_to="pages/%Y/%m/", blank=True)

    class Meta:
        ordering = ("key",)
        verbose_name = "Page content"
        verbose_name_plural = "Page content"

    def __str__(self):
        return self.get_key_display()


class Benefit(PublishedModel, TranslatableModel):
    title = models.CharField(max_length=120)
    title_ne = models.CharField(max_length=120, blank=True)
    description = models.CharField(max_length=255, blank=True)
    description_ne = models.CharField(max_length=255, blank=True)
    icon = models.CharField(max_length=32, default="✦")
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "title")

    def __str__(self):
        return self.title


class OrganizationMetric(PublishedModel, TranslatableModel):
    """Only publish figures that have been approved by the cooperative."""

    value = models.CharField(max_length=80, help_text="Use only a verified, approved figure.")
    label = models.CharField(max_length=120)
    label_ne = models.CharField(max_length=120, blank=True)
    note = models.CharField(max_length=180, blank=True)
    note_ne = models.CharField(max_length=180, blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "label")
        verbose_name = "Organization metric"
        verbose_name_plural = "Organization metrics"

    def __str__(self):
        return f"{self.label}: {self.value}"


class Testimonial(PublishedModel, TranslatableModel):
    quote = models.TextField()
    quote_ne = models.TextField(blank=True)
    name = models.CharField(max_length=150)
    name_ne = models.CharField(max_length=150, blank=True)
    role = models.CharField(max_length=120, blank=True)
    role_ne = models.CharField(max_length=120, blank=True)
    photo = models.ImageField(upload_to="testimonials/%Y/%m/", blank=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "name")

    def __str__(self):
        return self.name


class NewsCategory(TranslatableModel):
    """An editable bilingual grouping for public news and blog posts."""

    name = models.CharField(max_length=80, unique=True)
    name_ne = models.CharField(max_length=80, blank=True)
    slug = models.SlugField(unique=True)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("display_order", "name")
        verbose_name = "News category"
        verbose_name_plural = "News categories"

    def __str__(self):
        return self.name


class NewsPost(PublishedModel, TranslatableModel):
    title = models.CharField(max_length=220)
    title_ne = models.CharField(max_length=220, blank=True)
    slug = models.SlugField(unique=True)
    summary = models.TextField(blank=True)
    summary_ne = models.TextField(blank=True)
    body = models.TextField(blank=True)
    body_ne = models.TextField(blank=True)
    featured_image = models.ImageField(upload_to="news/%Y/%m/", blank=True)
    image_alt = models.CharField(max_length=180, blank=True)
    image_alt_ne = models.CharField(max_length=180, blank=True)
    category = models.ForeignKey(
        NewsCategory,
        on_delete=models.SET_NULL,
        related_name="posts",
        blank=True,
        null=True,
        help_text="Optional topic shown in the public blog filter.",
    )
    published_at = models.DateField()
    is_featured = models.BooleanField(default=False)

    class Meta:
        ordering = ("-published_at", "-created_at")
        verbose_name = "News post"
        verbose_name_plural = "News posts"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("news-detail", kwargs={"slug": self.slug})


class FeedbackMessage(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=50, blank=True)
    email = models.EmailField(blank=True)
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ("resolved", "-submitted_at")
        verbose_name = "Feedback message"
        verbose_name_plural = "Feedback messages"

    def __str__(self):
        return f"Feedback from {self.name}"


class CallbackRequest(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=50)
    purpose = models.CharField(max_length=160)
    submitted_at = models.DateTimeField(auto_now_add=True)
    resolved = models.BooleanField(default=False)

    class Meta:
        ordering = ("resolved", "-submitted_at")
        verbose_name = "Call-back request"
        verbose_name_plural = "Call-back requests"

    def __str__(self):
        return f"Call-back: {self.name}"


class FooterLink(PublishedModel, TranslatableModel):
    GROUP_SERVICES = "services"
    GROUP_QUICK = "quick"
    GROUP_IMPORTANT = "important"
    GROUP_CHOICES = [
        (GROUP_SERVICES, "Our services"),
        (GROUP_QUICK, "Quick links"),
        (GROUP_IMPORTANT, "Important links"),
    ]
    group = models.CharField(max_length=20, choices=GROUP_CHOICES)
    label = models.CharField(max_length=120)
    label_ne = models.CharField(max_length=120, blank=True)
    url = models.CharField(max_length=500, help_text="Use a local path or a full https:// URL.")
    open_in_new_tab = models.BooleanField(default=False)
    display_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ("group", "display_order", "label")
        verbose_name = "Footer link"
        verbose_name_plural = "Footer links"

    def __str__(self):
        return f"{self.get_group_display()}: {self.label}"


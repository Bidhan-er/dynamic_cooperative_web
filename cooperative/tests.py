from datetime import date, timedelta
from io import BytesIO

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.files.storage import InMemoryStorage
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone, translation
from PIL import Image

from .models import (
    CallbackRequest,
    CalendarPublication,
    ContactMessage,
    DownloadableFile,
    FeedbackMessage,
    Gallery,
    GalleryPhoto,
    HomePhoto,
    HomePopup,
    HomeSlide,
    NewsCategory,
    NewsPost,
    Notice,
    OrganizationMetric,
    Service,
    SiteSetting,
    TeamCategory,
    TeamMember,
)


def uploaded_png(name):
    buffer = BytesIO()
    Image.new("RGB", (2, 2), color=(45, 145, 75)).save(buffer, format="PNG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/png")


class PublicWebsiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        SiteSetting.objects.create(
            organization_name="Samriddhi Saving & Credit Cooperative Society Ltd.",
            nepali_name="समृद्धि बचत तथा ऋण सहकारी संस्था लिमिटेड",
            email="samriddhisahakari46@gmail.com",
            phone="०४६–५३०५२५",
            address="हरिवन न.पा.–११, सर्लाही",
        )
        Service.objects.create(
            title="Savings information",
            title_ne="बचत जानकारी",
            slug="savings",
            short_description="Verified saving information.",
            short_description_ne="प्रमाणित बचत जानकारी।",
            details="Service details.",
        )
        cls.notice = Notice.objects.create(
            title="Public notice",
            title_ne="सार्वजनिक सूचना",
            summary="Official notice summary.",
            published_at=date(2026, 10, 19),
        )
        cls.gallery = Gallery.objects.create(
            title="Member activities",
            title_ne="सदस्य गतिविधिहरू",
            slug="member-activities",
            body="See photographs from cooperative activities and events.",
            body_ne="सहकारी गतिविधि र कार्यक्रमका तस्बिरहरू हेर्नुहोस्।",
            thumbnail="gallery-thumbnails/member-activities-cover.jpg",
            thumbnail_alt="Samriddhi members at a cooperative activity",
            thumbnail_alt_ne="समृद्धि सहकारी गतिविधिमा सहभागी सदस्यहरू",
        )
        cls.gallery_photo = GalleryPhoto.objects.create(
            gallery=cls.gallery,
            image="galleries/member-activity.jpg",
            caption="Members at a cooperative event.",
            caption_ne="सहकारी कार्यक्रमका सदस्यहरू।",
            image_alt="Members attending a Samriddhi cooperative event",
            image_alt_ne="समृद्धि सहकारी कार्यक्रमका सदस्यहरू",
        )
        cls.fallback_gallery = Gallery.objects.create(
            title="Community outreach",
            slug="community-outreach",
            body="An album without a separate thumbnail.",
        )
        cls.fallback_gallery_photo = GalleryPhoto.objects.create(
            gallery=cls.fallback_gallery,
            image="galleries/community-outreach.jpg",
            image_alt="Community outreach activity",
        )
        cls.hidden_gallery = Gallery.objects.create(
            title="Private gallery",
            slug="private-gallery",
            body="This must not be visible.",
            is_published=False,
        )
        cls.hidden_gallery_photo = GalleryPhoto.objects.create(
            gallery=cls.gallery,
            image="galleries/private-photo.jpg",
            caption="This must not be visible.",
            is_published=False,
        )
        now = timezone.now()
        cls.home_popup = HomePopup.objects.create(
            title="Member service update",
            title_ne="सदस्य सेवा अपडेट",
            message="Our office information has been updated.",
            message_ne="हाम्रो कार्यालय जानकारी अद्यावधिक गरिएको छ।",
            image="popups/member-service-update.jpg",
            image_alt="Samriddhi member service update",
            image_alt_ne="समृद्धि सदस्य सेवा अपडेट",
            starts_at=now - timedelta(minutes=5),
            ends_at=now + timedelta(hours=1),
        )
        HomePopup.objects.create(
            title="Future message",
            message="This must not be visible yet.",
            starts_at=now + timedelta(hours=1),
            ends_at=now + timedelta(days=1),
        )
        HomePopup.objects.create(
            title="Expired message",
            message="This must not be visible.",
            starts_at=now - timedelta(days=2),
            ends_at=now - timedelta(minutes=1),
        )
        HomePopup.objects.create(
            title="Unpublished message",
            message="This must not be visible.",
            is_published=False,
        )
        cls.community_category = NewsCategory.objects.create(
            name="Community",
            name_ne="समुदाय",
            slug="community",
            display_order=1,
        )
        cls.financial_category = NewsCategory.objects.create(
            name="Financial literacy",
            name_ne="वित्तीय शिक्षा",
            slug="financial-literacy",
            display_order=2,
        )
        cls.news = NewsPost.objects.create(
            title="Community update",
            title_ne="सामुदायिक अपडेट",
            slug="community-update",
            summary="An official community update.",
            published_at=date(2026, 10, 19),
            category=cls.community_category,
        )
        cls.financial_news = NewsPost.objects.create(
            title="Financial planning workshop",
            title_ne="वित्तीय योजना कार्यशाला",
            slug="financial-planning-workshop",
            summary="Practical financial planning guidance for members.",
            summary_ne="सदस्यका लागि बचत तथा वित्तीय योजना सम्बन्धी जानकारी।",
            published_at=date(2026, 10, 20),
            category=cls.financial_category,
        )
        cls.current_calendar = CalendarPublication.objects.create(
            title="Annual cooperative calendar",
            title_ne="वार्षिक सहकारी क्यालेन्डर",
            period_label="2083/84",
            period_label_ne="२०८३/८४",
            summary="Current official dates and holidays.",
            summary_ne="हालका आधिकारिक मिति र बिदाहरू।",
            document="calendars/annual-calendar.pdf",
            published_at=date(2026, 10, 19),
            is_current=True,
        )
        cls.archived_calendar = CalendarPublication.objects.create(
            title="Previous cooperative calendar",
            period_label="2082/83",
            document="calendars/previous-calendar.pdf",
            published_at=date(2025, 10, 19),
        )
        CalendarPublication.objects.create(
            title="Unpublished calendar",
            period_label="2084/85",
            document="calendars/unpublished-calendar.pdf",
            published_at=date(2027, 10, 19),
            is_published=False,
        )

    def tearDown(self):
        # LocaleMiddleware activates the language used by a test request.
        # Reset it so a preceding /ne/ request cannot change a later URL
        # generated with reverse() in this shared test thread.
        translation.activate("en")
        super().tearDown()

    def test_public_pages_are_available(self):
        for name in (
            "home", "about", "chairman-message", "service-list", "notice-list", "news-list",
            "gallery-list", "report-list", "download-list", "calendar", "team-list", "branch-list", "contact",
        ):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_detail_pages_are_available(self):
        self.assertEqual(self.client.get(reverse("service-detail", args=["savings"])).status_code, 200)
        self.assertEqual(self.client.get(reverse("notice-detail", args=[self.notice.pk])).status_code, 200)
        self.assertEqual(self.client.get(reverse("news-detail", args=[self.news.slug])).status_code, 200)
        self.assertEqual(self.client.get(reverse("gallery-detail", args=[self.gallery.slug])).status_code, 200)

    def test_nepali_public_routes_are_available(self):
        response = self.client.get("/ne/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'lang="ne"')
        self.assertContains(response, "समृद्धि")
        self.assertContains(response, "सदस्य सेवा अपडेट")
        self.assertEqual(self.client.get("/ne/services/savings/").status_code, 200)
        self.assertEqual(self.client.get("/ne/gallery/").status_code, 200)
        self.assertEqual(self.client.get("/ne/calendar/").status_code, 200)

    def test_team_page_uses_admin_defined_categories_and_optional_member_details(self):
        loan_officers = TeamCategory.objects.create(
            title="Loan officers",
            title_ne="ऋण अधिकृतहरू",
            display_order=10,
        )
        employees = TeamCategory.objects.create(
            title="Employees",
            title_ne="कर्मचारीहरू",
            display_order=20,
        )
        TeamMember.objects.create(
            category=loan_officers,
            name="Bimal Thapa",
            name_ne="बिमल थापा",
            role="Loan Officer",
            role_ne="ऋण अधिकृत",
            phone="9800000000",
        )
        # A name is the only required personal detail, so this must still be public.
        TeamMember.objects.create(
            category=employees,
            name="Asha Rai",
            name_ne="आशा राई",
            display_order=1,
        )
        TeamMember.objects.create(
            category=employees,
            name="Hidden employee",
            is_published=False,
        )
        private_category = TeamCategory.objects.create(
            title="Private committee",
            is_published=False,
        )
        TeamMember.objects.create(
            category=private_category,
            name="Private person",
        )

        response = self.client.get(reverse("team-list"))

        self.assertContains(response, "Loan officers")
        self.assertContains(response, "Bimal Thapa")
        self.assertContains(response, "Loan Officer")
        self.assertContains(response, "9800000000")
        self.assertContains(response, "Employees")
        self.assertContains(response, "Asha Rai")
        self.assertLess(
            response.content.index(b"Loan officers"),
            response.content.index(b"Employees"),
        )
        self.assertNotContains(response, "Hidden employee")
        self.assertNotContains(response, "Private committee")
        self.assertNotContains(response, "Private person")

        nepali_response = self.client.get("/ne/team/")
        self.assertContains(nepali_response, "ऋण अधिकृतहरू")
        self.assertContains(nepali_response, "बिमल थापा")
        self.assertContains(nepali_response, "कर्मचारीहरू")
        self.assertContains(nepali_response, "आशा राई")

    def test_calendar_shows_current_pdf_and_published_archive_only(self):
        response = self.client.get(reverse("calendar"))
        self.assertContains(response, "Annual cooperative calendar")
        self.assertContains(response, self.current_calendar.document.url)
        self.assertContains(response, "Previous cooperative calendar")
        self.assertNotContains(response, "Unpublished calendar")
        self.assertContains(response, 'type="application/pdf"')

    def test_calendar_is_a_top_level_navigation_link(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, f'href="{reverse("calendar")}"')

    def test_gallery_shows_published_albums_and_photos_only(self):
        with translation.override("en"):
            list_response = self.client.get(reverse("gallery-list"))

            self.assertContains(list_response, "Member activities")
            self.assertContains(list_response, "See photographs from cooperative activities and events.")
            self.assertContains(list_response, self.gallery.thumbnail.url)
            self.assertNotContains(list_response, self.gallery_photo.image.url)
            self.assertContains(list_response, self.fallback_gallery_photo.image.url)
            self.assertContains(list_response, reverse("gallery-detail", args=[self.gallery.slug]))
            self.assertNotContains(list_response, "Private gallery")
            self.assertNotContains(list_response, self.hidden_gallery_photo.image.url)

            detail_response = self.client.get(reverse("gallery-detail", args=[self.gallery.slug]))
            self.assertContains(detail_response, "Member activities")
            self.assertContains(detail_response, "Members at a cooperative event.")
            self.assertContains(detail_response, self.gallery_photo.image.url)
            self.assertNotContains(detail_response, self.hidden_gallery_photo.image.url)

    def test_gallery_localizes_album_and_photo_content(self):
        list_response = self.client.get("/ne/gallery/")
        self.assertContains(list_response, "समृद्धि सहकारी गतिविधिमा सहभागी सदस्यहरू")

        response = self.client.get("/ne/gallery/member-activities/")

        self.assertContains(response, "सदस्य गतिविधिहरू")
        self.assertContains(response, "सहकारी गतिविधि र कार्यक्रमका तस्बिरहरू हेर्नुहोस्।")
        self.assertContains(response, "सहकारी कार्यक्रमका सदस्यहरू।")

    def test_gallery_admin_bulk_upload_creates_multiple_photos(self):
        admin_user = get_user_model().objects.create_superuser(
            username="gallery-admin",
            email="gallery-admin@example.com",
            password="safe-test-password",
        )
        self.client.force_login(admin_user)

        image_field = GalleryPhoto._meta.get_field("image")
        original_storage = image_field.storage
        image_field.storage = InMemoryStorage()
        try:
            response = self.client.post(
                reverse("admin:cooperative_gallery_add"),
                {
                    "title": "Bulk upload album",
                    "slug": "bulk-upload-album",
                    "body": "Two photos were selected together.",
                    "display_order": "0",
                    "is_published": "on",
                    "upload_photos": [uploaded_png("first.png"), uploaded_png("second.png")],
                    "photos-TOTAL_FORMS": "0",
                    "photos-INITIAL_FORMS": "0",
                    "photos-MIN_NUM_FORMS": "0",
                    "photos-MAX_NUM_FORMS": "1000",
                },
            )
        finally:
            image_field.storage = original_storage

        self.assertEqual(response.status_code, 302)
        gallery = Gallery.objects.get(slug="bulk-upload-album")
        self.assertEqual(gallery.photos.count(), 2)
        self.assertEqual(list(gallery.photos.values_list("display_order", flat=True)), [0, 1])

    def test_homepage_popup_uses_active_admin_message(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.context["home_popup"], self.home_popup)
        self.assertContains(response, 'data-home-popup')
        self.assertContains(response, "Member service update")
        self.assertContains(response, self.home_popup.image.url)
        self.assertContains(response, 'data-home-popup-close')
        self.assertNotContains(response, "Future message")
        self.assertNotContains(response, "Expired message")
        self.assertNotContains(response, "Unpublished message")
        self.assertNotContains(response, "Read full notice")

    def test_homepage_popup_is_hidden_when_no_admin_message_is_active(self):
        HomePopup.objects.filter(pk=self.home_popup.pk).update(is_published=False)

        response = self.client.get(reverse("home"))

        self.assertIsNone(response.context["home_popup"])
        self.assertNotContains(response, 'data-home-popup')

    def test_homepage_renders_independent_photo_and_message_carousels(self):
        featured_slide = HomeSlide.objects.create(
            title="Quick and easy loan approval",
            subtitle="Support for members when they need it.",
            button_label="Explore services",
            button_url="/services/",
            display_order=1,
        )
        HomeSlide.objects.create(
            title="Your trusted financial partner",
            subtitle="Clear cooperative information for every member.",
            display_order=2,
        )
        HomePhoto.objects.create(
            title="Samriddhi members at a cooperative programme",
            image="home-photos/member-programme.jpg",
            image_alt="Samriddhi members at a cooperative programme",
            display_order=1,
        )
        HomePhoto.objects.create(
            title="Samriddhi members at a cooperative ceremony",
            image="home-photos/member-ceremony.jpg",
            image_alt="Samriddhi members at a cooperative ceremony",
            display_order=2,
        )
        quick_download = DownloadableFile.objects.create(
            title="Membership application form",
            description="An approved form for prospective members.",
            document="downloads/membership-application.pdf",
            is_quick_link=True,
        )

        response = self.client.get(reverse("home"))

        self.assertContains(response, 'class="home-intro"')
        self.assertContains(response, 'data-photo-carousel')
        self.assertContains(response, 'data-photo-carousel-interval="2200"')
        self.assertContains(response, "home-photo-slide__media")
        self.assertContains(response, 'data-photo-carousel-previous')
        self.assertContains(response, 'data-photo-carousel-next')
        self.assertContains(response, 'data-photo-carousel-dot="0"')
        self.assertContains(response, 'class="home-message-section"')
        self.assertContains(response, "data-carousel")
        self.assertContains(response, "hero-slide")
        self.assertContains(response, "home-photos/member-programme.jpg")
        self.assertContains(response, "data-carousel-previous")
        self.assertContains(response, "data-carousel-next")
        self.assertContains(response, 'data-carousel-dot="0"')
        self.assertContains(response, "Membership application form")
        self.assertContains(response, quick_download.document.url)

    def test_homepage_renders_bilingual_leadership_messages_and_latest_notice_rail(self):
        profile = SiteSetting.objects.get()
        profile.chairman_message_title = "Building together"
        profile.chairman_message_title_ne = "सँगै अगाडि बढ्दै"
        profile.chairman_message = "A chairperson message for every member in our community."
        profile.chairman_message_ne = "हाम्रो समुदायका हरेक सदस्यका लागि अध्यक्षको सन्देश।"
        profile.chairman_name = "Sita Thapa"
        profile.chairman_name_ne = "सीता थापा"
        profile.chairman_photo = "profile/chairperson-message.png"
        profile.ceo_message_title = "Service with purpose"
        profile.ceo_message_title_ne = "उद्देश्यसहितको सेवा"
        profile.ceo_message = "We are committed to clear, responsible service for every member."
        profile.ceo_message_ne = "हामी हरेक सदस्यका लागि स्पष्ट र जिम्मेवार सेवाप्रति प्रतिबद्ध छौँ।"
        profile.ceo_name = "Anil Karki"
        profile.ceo_name_ne = "अनिल कार्की"
        profile.ceo_role = "Chief Executive Officer"
        profile.ceo_role_ne = "प्रमुख कार्यकारी अधिकृत"
        profile.ceo_photo = "profile/ceo-message.png"
        profile.save()

        english_response = self.client.get(reverse("home"))

        self.assertContains(english_response, 'class="home-latest"')
        self.assertContains(english_response, "Public notice")
        self.assertContains(english_response, reverse("notice-detail", args=[self.notice.pk]))
        self.assertContains(english_response, 'class="leadership-messages"')
        self.assertContains(english_response, "leadership-message--chairman")
        self.assertContains(english_response, "Building together")
        self.assertContains(english_response, "chairperson message for every member")
        self.assertContains(english_response, "Sita Thapa")
        self.assertContains(english_response, profile.chairman_photo.url)
        self.assertContains(english_response, reverse("chairman-message"))
        self.assertContains(english_response, "leadership-message--ceo")
        self.assertContains(english_response, "Service with purpose")
        self.assertContains(english_response, "clear, responsible service")
        self.assertContains(english_response, "Anil Karki")
        self.assertContains(english_response, "Chief Executive Officer")
        self.assertContains(english_response, profile.ceo_photo.url)
        self.assertContains(english_response, 'class="leadership-message__read-more"')
        self.assertContains(english_response, 'class="leadership-message__full"')

        nepali_response = self.client.get("/ne/")

        self.assertContains(nepali_response, "सँगै अगाडि बढ्दै")
        self.assertContains(nepali_response, "हरेक सदस्यका लागि अध्यक्षको सन्देश")
        self.assertContains(nepali_response, "सीता थापा")
        self.assertContains(nepali_response, "उद्देश्यसहितको सेवा")
        self.assertContains(nepali_response, "स्पष्ट र जिम्मेवार सेवाप्रति")
        self.assertContains(nepali_response, "अनिल कार्की")
        self.assertContains(nepali_response, "प्रमुख कार्यकारी अधिकृत")
        self.assertContains(nepali_response, "सार्वजनिक सूचना")

    def test_home_popup_requires_an_end_time_later_than_its_start_time(self):
        now = timezone.now()
        popup = HomePopup(
            title="Invalid schedule",
            starts_at=now,
            ends_at=now,
        )

        with self.assertRaises(ValidationError):
            popup.full_clean()

    def test_news_blog_supports_category_and_bilingual_search(self):
        NewsPost.objects.create(
            title="Draft financial update",
            slug="draft-financial-update",
            summary="This is not public.",
            published_at=date(2026, 10, 21),
            category=self.financial_category,
            is_published=False,
        )

        category_response = self.client.get("/news/", {"category": "financial-literacy"})
        self.assertContains(category_response, "Financial planning workshop")
        self.assertNotContains(category_response, "Community update")
        self.assertNotContains(category_response, "Draft financial update")
        self.assertContains(category_response, 'value="financial-literacy" selected')
        self.assertEqual(list(category_response.context["categories"]), [
            self.community_category,
            self.financial_category,
        ])

        english_search = self.client.get("/news/", {"q": "planning"})
        self.assertContains(english_search, "Financial planning workshop")
        self.assertNotContains(english_search, "Community update")

        nepali_search = self.client.get("/news/", {"q": "बचत"})
        self.assertContains(nepali_search, "Financial planning workshop")
        self.assertNotContains(nepali_search, "Community update")

    def test_unknown_news_category_safely_returns_no_results(self):
        response = self.client.get("/news/", {"category": "not-a-topic"})

        self.assertContains(response, "No matching updates found")
        self.assertNotContains(response, "Financial planning workshop")
        self.assertNotContains(response, "Community update")

    def test_nepali_news_blog_localizes_category_and_links(self):
        response = self.client.get("/ne/news/", {"category": "financial-literacy"})

        self.assertContains(response, "वित्तीय योजना कार्यशाला")
        self.assertContains(response, "वित्तीय शिक्षा")
        self.assertContains(response, 'href="/ne/news/financial-planning-workshop/"')
        self.assertContains(response, 'href="/ne/news/"')

    def test_news_blog_pagination_preserves_active_filters(self):
        for number in range(13):
            NewsPost.objects.create(
                title=f"Member update {number}",
                slug=f"member-update-{number}",
                summary="News for cooperative members.",
                published_at=date(2026, 9, 1),
                category=self.community_category,
            )

        response = self.client.get("/news/", {"q": "member", "category": "community"})

        self.assertEqual(response.context["news"].paginator.num_pages, 2)
        self.assertContains(response, "?q=member&amp;category=community&amp;page=2")

        second_page = self.client.get("/news/", {
            "q": "member",
            "category": "community",
            "page": 2,
        })
        self.assertEqual(second_page.context["news"].number, 2)
        self.assertEqual(second_page.context["news"][0].category, self.community_category)

    def test_new_published_current_calendar_moves_previous_one_to_archive(self):
        new_calendar = CalendarPublication.objects.create(
            title="Next annual cooperative calendar",
            period_label="2084/85",
            document="calendars/next-calendar.pdf",
            published_at=date(2027, 10, 19),
            is_current=True,
        )

        self.current_calendar.refresh_from_db()
        self.assertTrue(new_calendar.is_current)
        self.assertFalse(self.current_calendar.is_current)

    def test_contact_form_creates_general_enquiry(self):
        response = self.client.post(reverse("contact"), {
            "name": "Test Member",
            "phone": "9800000000",
            "email": "member@example.com",
            "purpose": "General information",
            "message": "Please share office hours.",
        })
        self.assertRedirects(response, reverse("contact"))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_contact_page_shows_an_address_map_and_staff_editable_directions(self):
        profile = SiteSetting.objects.get()
        profile.latitude = "27.090306"
        profile.longitude = "85.553306"
        profile.save()

        response = self.client.get(reverse("contact"))
        self.assertContains(response, 'class="contact-map"')
        self.assertContains(response, "output=embed")
        self.assertContains(response, "27.090306%2C85.553306")
        self.assertContains(response, "destination=27.090306%2C85.553306")
        self.assertContains(response, 'loading="lazy"')

    def test_feedback_and_callback_forms_create_staff_inbox_entries(self):
        feedback = self.client.post(reverse("submit-feedback"), {
            "name": "Test Member",
            "phone": "9800000000",
            "email": "member@example.com",
            "message": "Helpful information.",
            "next": "/",
        })
        self.assertRedirects(feedback, "/")
        self.assertEqual(FeedbackMessage.objects.count(), 1)

        callback = self.client.post(reverse("callback-request"), {
            "name": "Test Member",
            "phone": "9800000000",
            "purpose": "Service information",
            "next": "/",
        })
        self.assertRedirects(callback, "/")
        self.assertEqual(CallbackRequest.objects.count(), 1)

    def test_admin_requires_authentication(self):
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code, 302)
        self.assertIn("/admin/login/", response.url)

    def test_home_slide_and_right_photo_admin_are_separate(self):
        admin_user = get_user_model().objects.create_superuser(
            username="hero-photo-editor",
            email="hero-photo-editor@example.com",
            password="safe-test-password",
        )
        slide = HomeSlide.objects.create(
            title="Photo-editable home slide",
            subtitle="Staff can replace its right-side photo.",
        )
        self.client.force_login(admin_user)

        add_response = self.client.get(reverse("admin:cooperative_homeslide_add"))
        change_response = self.client.get(
            reverse("admin:cooperative_homeslide_change", args=[slide.pk])
        )
        photo_add_response = self.client.get(reverse("admin:cooperative_homephoto_add"))

        self.assertEqual(add_response.status_code, 200)
        self.assertEqual(change_response.status_code, 200)
        self.assertEqual(photo_add_response.status_code, 200)
        self.assertNotContains(add_response, 'name="image"')
        self.assertNotContains(change_response, 'name="image"')
        self.assertContains(add_response, "Left-side home highlight")
        self.assertContains(photo_add_response, 'name="image"')
        self.assertContains(photo_add_response, 'name="upload_photos"')
        self.assertContains(photo_add_response, "right-hand home-page photo carousel")

    def test_admin_nepali_fields_load_the_legacy_preeti_converter(self):
        admin_user = get_user_model().objects.create_superuser(
            username="nepali-editor",
            email="nepali-editor@example.com",
            password="safe-test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("admin:cooperative_notice_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "js/admin-preeti-unicode.js")
        self.assertContains(response, "js/admin-nepali-paste.js")
        self.assertContains(response, "css/admin-nepali-paste.css")

    def test_admin_notice_form_includes_an_optional_public_thumbnail(self):
        admin_user = get_user_model().objects.create_superuser(
            username="notice-thumbnail-editor",
            email="notice-thumbnail-editor@example.com",
            password="safe-test-password",
        )
        self.client.force_login(admin_user)

        response = self.client.get(reverse("admin:cooperative_notice_add"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="featured_image"')
        self.assertContains(response, 'name="image_alt"')
        self.assertContains(response, 'name="image_alt_ne"')
        self.assertContains(response, "public notice card")

    def test_homepage_includes_local_search_and_social_metadata(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, 'rel="canonical"')
        self.assertContains(response, 'hreflang="ne"')
        self.assertContains(response, 'property="og:title"')
        self.assertContains(response, '"@type": "FinancialService"')
        self.assertContains(response, "Cooperative in Harion, Sarlahi, Nepal")
        self.assertContains(response, "Harion, Sarlahi, Nepal")

    def test_homepage_metrics_are_ready_for_count_up_animation(self):
        OrganizationMetric.objects.create(
            value="2,050,916,380.25",
            label="Assets",
            label_ne="सम्पत्ति",
            note="Verified financial figure.",
            note_ne="प्रमाणित वित्तीय तथ्याङ्क।",
            display_order=1,
        )

        response = self.client.get(reverse("home"))
        self.assertContains(response, 'class="our-numbers"')
        self.assertContains(response, 'class="our-number-card"')
        self.assertContains(response, "metric-counter")
        self.assertContains(response, 'data-counter="2,050,916,380.25"')
        self.assertContains(response, "Assets")
        self.assertContains(response, "Verified financial figure.")

        nepali_response = self.client.get("/ne/")
        self.assertContains(nepali_response, "सम्पत्ति")
        self.assertContains(nepali_response, "प्रमाणित वित्तीय तथ्याङ्क")

    def test_robots_and_bilingual_sitemap_are_available(self):
        robots = self.client.get(reverse("robots-txt"))
        self.assertEqual(robots.status_code, 200)
        self.assertEqual(robots["Content-Type"], "text/plain")
        self.assertContains(robots, "Disallow: /admin/")
        self.assertContains(robots, "Sitemap:")

        sitemap = self.client.get(reverse("sitemap"))
        self.assertEqual(sitemap.status_code, 200)
        self.assertEqual(sitemap["Content-Type"], "application/xml")
        self.assertContains(sitemap, "/services/savings/")
        self.assertContains(sitemap, "/ne/services/savings/")
        self.assertContains(sitemap, "/news/community-update/")
        self.assertContains(sitemap, "/calendar/")
        self.assertContains(sitemap, "/ne/calendar/")

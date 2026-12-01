from django.core.management.base import BaseCommand

from cooperative.models import (
    Benefit,
    Branch,
    FooterLink,
    HomeSection,
    HomeSlide,
    OrganizationMetric,
    PageContent,
    Service,
    SiteSetting,
)


def fill_blank(instance, **values):
    changed = False
    for field_name, value in values.items():
        if not getattr(instance, field_name, None):
            setattr(instance, field_name, value)
            changed = True
    if changed:
        instance.save()


class Command(BaseCommand):
    help = "Create Samriddhi-branded starter CMS content without overwriting staff edits."

    def handle(self, *args, **options):
        profile, created = SiteSetting.objects.get_or_create(
            defaults={
                "organization_name": "Samriddhi Saving & Credit Cooperative Society Ltd.",
                "nepali_name": "समृद्धि बचत तथा ऋण सहकारी संस्था लिमिटेड",
                "email": "samriddhisahakari46@gmail.com",
                "phone": "०४६–५३०५२५",
                "address": "हरिवन न.पा.–११, सर्लाही",
                "address_ne": "हरिवन न.पा.–११, सर्लाही",
                "locality": "Harion",
                "region": "Sarlahi",
                "country": "Nepal",
                "country_code": "NP",
                "latitude": "27.090306",
                "longitude": "85.553306",
                "introduction": "Samriddhi Saving & Credit Cooperative Society Ltd. is building a clear, member-focused public information service.",
                "introduction_ne": "समृद्धि बचत तथा ऋण सहकारी संस्था लिमिटेड सदस्यकेन्द्रित सार्वजनिक सूचना सेवा विकास गर्दैछ।",
                "mission": "Add the cooperative's approved mission statement in the staff dashboard.",
                "mission_ne": "कृपया सहकारीको स्वीकृत लक्ष्य व्यवस्थापनबाट थप्नुहोस्।",
                "vision": "Add the cooperative's approved vision statement in the staff dashboard.",
                "vision_ne": "कृपया सहकारीको स्वीकृत दृष्टि व्यवस्थापनबाट थप्नुहोस्।",
                "tagline": "Saving and credit cooperative information for Harion, Sarlahi, Nepal.",
                "tagline_ne": "हरिवन, सर्लाही, नेपालका लागि बचत तथा ऋण सहकारी जानकारी।",
                "motto": "Clear information, responsible cooperation, and member support.",
                "motto_ne": "स्पष्ट जानकारी, जिम्मेवार सहकार्य र सदस्य सहयोग।",
                "about_heading": "Together with our members",
                "about_heading_ne": "सदस्यहरूसँगै अघि बढ्दै",
                "about_content": "Add the cooperative's approved history, values, and community profile from the staff CMS before public launch.",
                "about_content_ne": "सार्वजनिक प्रकाशन अघि सहकारीको स्वीकृत इतिहास, मूल्य र सामुदायिक परिचय व्यवस्थापनबाट थप्नुहोस्।",
            },
        )
        if created:
            self.stdout.write(self.style.SUCCESS("Created organization profile."))
        else:
            fill_blank(
                profile,
                address_ne="हरिवन न.पा.–११, सर्लाही",
                locality="Harion",
                region="Sarlahi",
                country="Nepal",
                country_code="NP",
                latitude="27.090306",
                longitude="85.553306",
                tagline="Saving and credit cooperative information for Harion, Sarlahi, Nepal.",
                tagline_ne="हरिवन, सर्लाही, नेपालका लागि बचत तथा ऋण सहकारी जानकारी।",
                motto="Clear information, responsible cooperation, and member support.",
                motto_ne="स्पष्ट जानकारी, जिम्मेवार सहकार्य र सदस्य सहयोग।",
                introduction_ne="समृद्धि बचत तथा ऋण सहकारी संस्था लिमिटेड सदस्यकेन्द्रित सार्वजनिक सूचना सेवा विकास गर्दैछ।",
                about_heading="Together with our members",
                about_heading_ne="सदस्यहरूसँगै अघि बढ्दै",
                about_content="Add the cooperative's approved history, values, and community profile from the staff CMS before public launch.",
                about_content_ne="सार्वजनिक प्रकाशन अघि सहकारीको स्वीकृत इतिहास, मूल्य र सामुदायिक परिचय व्यवस्थापनबाट थप्नुहोस्।",
            )
            self.stdout.write("Organization profile kept; blank new fields received starter copy.")

        Branch.objects.get_or_create(
            name="Central Office",
            defaults={
                "name_ne": "केन्द्रीय कार्यालय",
                "kind": Branch.KIND_OFFICE,
                "address": "Harion Municipality–11, Sarlahi, Nepal",
                "address_ne": "हरिवन न.पा.–११, सर्लाही",
                "phone": "०४६–५३०५२५",
                "email": "samriddhisahakari46@gmail.com",
                "display_order": 1,
            },
        )

        starter_services = [
            (
                "Savings information", "बचत जानकारी", "savings",
                "Add approved savings products, rates, and account requirements.",
                "स्वीकृत बचत योजना, ब्याजदर र खाता आवश्यकताहरू थप्नुहोस्।", "✦", 1,
            ),
            (
                "Loan information", "ऋण जानकारी", "loans",
                "Add approved loan products, eligibility, rates, and repayment terms.",
                "स्वीकृत ऋण योजना, योग्यता, ब्याजदर र भुक्तानी सर्तहरू थप्नुहोस्।", "◈", 2,
            ),
            (
                "Member support", "सदस्य सहयोग", "member-support",
                "Add service hours, contact options, and member support guidance.",
                "सेवा समय, सम्पर्क विकल्प र सदस्य सहयोग जानकारी थप्नुहोस्।", "◎", 3,
            ),
        ]
        for title, title_ne, slug, description, description_ne, icon, order in starter_services:
            service, was_created = Service.objects.get_or_create(
                slug=slug,
                defaults={
                    "title": title,
                    "title_ne": title_ne,
                    "short_description": description,
                    "short_description_ne": description_ne,
                    "details": "This starter entry must be replaced with verified cooperative information before public launch.",
                    "details_ne": "सार्वजनिक प्रकाशन अघि यो प्रारम्भिक विवरण स्वीकृत सहकारी जानकारीले बदल्नुहोस्।",
                    "icon": icon,
                    "is_featured": True,
                    "display_order": order,
                },
            )
            if not was_created:
                fill_blank(service, title_ne=title_ne, short_description_ne=description_ne, is_featured=True)

        HomeSlide.objects.get_or_create(
            title="Samriddhi Sahakari",
            defaults={
                "title_ne": "समृद्धि सहकारी",
                "subtitle": "Official saving and credit cooperative information for Harion, Sarlahi, Nepal.",
                "subtitle_ne": "हरिवन, सर्लाही, नेपालका लागि आधिकारिक बचत तथा ऋण सहकारी जानकारी।",
                "button_label": "Explore services",
                "button_label_ne": "सेवाहरू हेर्नुहोस्",
                "button_url": "/services/",
                "display_order": 1,
            },
        )

        section_defaults = {
            HomeSection.KEY_ABOUT: ("About us", "हाम्रो बारेमा", "A cooperative information portal for Harion, Sarlahi", "हरिवन, सर्लाहीका लागि सहकारी सूचना पोर्टल", "Publish the cooperative's approved story, purpose, and public profile here.", "यहाँ सहकारीको स्वीकृत परिचय, उद्देश्य र सार्वजनिक प्रोफाइल प्रकाशित गर्नुहोस्।", "Learn more", "थप जान्नुहोस्", "/about/"),
            HomeSection.KEY_BENEFITS: ("Our benefits", "हाम्रा विशेषताहरू", "Clear support for members and the community", "सदस्य र समुदायका लागि स्पष्ट सहयोग", "Explore verified information and helpful public resources in one official place.", "एक आधिकारिक स्थानमा प्रमाणित जानकारी र उपयोगी सार्वजनिक स्रोतहरू हेर्नुहोस्।", "", "", ""),
            HomeSection.KEY_METRICS: ("Our numbers", "हाम्रा तथ्याङ्कहरू", "Samriddhi at a glance", "समृद्धि एक नजरमा", "Approved organizational figures and service milestones.", "स्वीकृत संस्थागत तथ्याङ्क र सेवा उपलब्धिहरू।", "", "", ""),
            HomeSection.KEY_FEEDBACK: ("Your feedback", "तपाईंको प्रतिक्रिया", "Your feedback matters to us", "तपाईंको प्रतिक्रिया हाम्रो लागि महत्त्वपूर्ण छ", "Share general feedback to help improve our public information service.", "सार्वजनिक सूचना सेवा सुधार गर्न सामान्य प्रतिक्रिया पठाउनुहोस्।", "", "", ""),
            HomeSection.KEY_SERVICES: ("Our services", "हाम्रा सेवाहरू", "Explore our service areas", "हाम्रा सेवा क्षेत्रहरू हेर्नुहोस्", "Service descriptions are reviewed and published by authorized cooperative staff.", "सेवा विवरणहरू अधिकृत सहकारी कर्मचारीले समीक्षा गरी प्रकाशित गर्छन्।", "", "", ""),
            HomeSection.KEY_TESTIMONIALS: ("Member voices", "सदस्यका भनाइ", "What members share", "सदस्यले के भन्छन्", "Member feedback is published only with permission.", "सदस्यको प्रतिक्रिया अनुमतिसहित मात्र प्रकाशित गरिन्छ।", "", "", ""),
            HomeSection.KEY_NEWS: ("Latest", "ताजा", "News", "समाचार", "", "", "", "", ""),
            HomeSection.KEY_NOTICES: ("Important", "महत्त्वपूर्ण", "Notices", "सूचनाहरू", "", "", "", "", ""),
            HomeSection.KEY_CALLBACK: ("Request a call back", "कल-ब्याक अनुरोध", "We shall get in touch soon", "हामी चाँडै सम्पर्क गर्नेछौँ", "Send a general request and the cooperative can contact you using the details you provide.", "सामान्य अनुरोध पठाउनुहोस्, तपाईंले दिएका विवरणमार्फत सहकारीले सम्पर्क गर्नेछ।", "", "", ""),
        }
        for key, values in section_defaults.items():
            eyebrow, eyebrow_ne, heading, heading_ne, body, body_ne, label, label_ne, url = values
            HomeSection.objects.get_or_create(
                key=key,
                defaults={
                    "eyebrow": eyebrow,
                    "eyebrow_ne": eyebrow_ne,
                    "heading": heading,
                    "heading_ne": heading_ne,
                    "body": body,
                    "body_ne": body_ne,
                    "button_label": label,
                    "button_label_ne": label_ne,
                    "button_url": url,
                },
            )

        # These are deliberately labelled starter cards rather than made-up
        # cooperative statistics. Staff replace the dash with approved figures
        # in Admin → Organization metrics before public launch.
        if not OrganizationMetric.objects.exists():
            metric_starters = [
                ("—", "Members", "सदस्यहरू", "Add an approved figure in Admin.", "व्यवस्थापनबाट प्रमाणित तथ्याङ्क थप्नुहोस्।", 1),
                ("—", "Total savings", "कुल बचत", "Add an approved figure in Admin.", "व्यवस्थापनबाट प्रमाणित तथ्याङ्क थप्नुहोस्।", 2),
                ("—", "Total loans", "कुल ऋण", "Add an approved figure in Admin.", "व्यवस्थापनबाट प्रमाणित तथ्याङ्क थप्नुहोस्।", 3),
                ("—", "Service centers", "सेवा केन्द्रहरू", "Add an approved figure in Admin.", "व्यवस्थापनबाट प्रमाणित तथ्याङ्क थप्नुहोस्।", 4),
                ("—", "Years of service", "सेवा वर्ष", "Add an approved figure in Admin.", "व्यवस्थापनबाट प्रमाणित तथ्याङ्क थप्नुहोस्।", 5),
                ("—", "Member support", "सदस्य सहयोग", "Add an approved figure in Admin.", "व्यवस्थापनबाट प्रमाणित तथ्याङ्क थप्नुहोस्।", 6),
            ]
            for value, label, label_ne, note, note_ne, display_order in metric_starters:
                OrganizationMetric.objects.create(
                    value=value,
                    label=label,
                    label_ne=label_ne,
                    note=note,
                    note_ne=note_ne,
                    display_order=display_order,
                    is_published=False,
                )

        page_defaults = {
            PageContent.KEY_ABOUT: ("About us", "हाम्रो बारेमा", "Samriddhi Sahakari", "समृद्धि सहकारी", "Learn about our cooperative, purpose, and public information service.", "हाम्रो सहकारी, उद्देश्य र सार्वजनिक सूचना सेवाबारे जान्नुहोस्।", "About Samriddhi Sahakari | Harion, Sarlahi, Nepal", "समृद्धि सहकारी | हरिवन, सर्लाही, नेपाल", "Learn about Samriddhi Sahakari, a saving and credit cooperative in Harion, Sarlahi, Nepal.", "हरिवन, सर्लाही, नेपालमा रहेको समृद्धि सहकारीबारे जान्नुहोस्।"),
            PageContent.KEY_CHAIRMAN: ("Leadership", "नेतृत्व", "Chairman's message", "अध्यक्षको सन्देश", "A message from the cooperative's leadership.", "सहकारी नेतृत्वबाट सन्देश।", "Chairman's Message | Samriddhi Sahakari", "अध्यक्षको सन्देश | समृद्धि सहकारी", "Read the approved chairman's message from Samriddhi Sahakari.", "समृद्धि सहकारीको स्वीकृत अध्यक्ष सन्देश पढ्नुहोस्।"),
            PageContent.KEY_SERVICES: ("Services", "सेवाहरू", "Our service areas", "हाम्रा सेवा क्षेत्रहरू", "Review approved cooperative service information before visiting or contacting us.", "भेट्न वा सम्पर्क गर्नुअघि स्वीकृत सहकारी सेवा जानकारी हेर्नुहोस्।", "Services | Samriddhi Sahakari, Harion, Sarlahi", "सेवाहरू | समृद्धि सहकारी, हरिवन, सर्लाही", "Explore verified service information from Samriddhi Sahakari.", "समृद्धि सहकारीबाट प्रमाणित सेवा जानकारी हेर्नुहोस्।"),
            PageContent.KEY_REPORTS: ("Transparency", "पारदर्शिता", "Reports", "प्रतिवेदनहरू", "Published reports and financial documents from the cooperative.", "सहकारीबाट प्रकाशित प्रतिवेदन र वित्तीय कागजातहरू।", "Reports | Samriddhi Sahakari", "प्रतिवेदनहरू | समृद्धि सहकारी", "Access published reports from Samriddhi Sahakari.", "समृद्धि सहकारीबाट प्रकाशित प्रतिवेदनहरू हेर्नुहोस्।"),
            PageContent.KEY_DOWNLOADS: ("Resources", "स्रोतहरू", "Downloads and forms", "डाउनलोड र फारम", "Download approved forms and public documents from Samriddhi Sahakari.", "समृद्धि सहकारीबाट स्वीकृत फारम र सार्वजनिक कागजात डाउनलोड गर्नुहोस्।", "Downloads and Forms | Samriddhi Sahakari", "डाउनलोड र फारम | समृद्धि सहकारी", "Download approved forms and documents from Samriddhi Sahakari.", "समृद्धि सहकारीबाट स्वीकृत फारम र कागजात डाउनलोड गर्नुहोस्।"),
            PageContent.KEY_CALENDAR: ("Important dates", "महत्त्वपूर्ण मितिहरू", "Cooperative calendar", "सहकारी क्यालेन्डर", "View the official calendar published by Samriddhi Sahakari.", "समृद्धि सहकारीद्वारा प्रकाशित आधिकारिक क्यालेन्डर हेर्नुहोस्।", "Calendar | Samriddhi Sahakari, Harion, Sarlahi", "क्यालेन्डर | समृद्धि सहकारी, हरिवन, सर्लाही", "View and download the official Samriddhi Sahakari calendar.", "समृद्धि सहकारीको आधिकारिक क्यालेन्डर हेर्नुहोस् र डाउनलोड गर्नुहोस्।"),
            PageContent.KEY_NEWS: ("Latest updates", "ताजा अपडेट", "News", "समाचार", "News and community updates from Samriddhi Sahakari.", "समृद्धि सहकारीका समाचार र सामुदायिक अपडेटहरू।", "News | Samriddhi Sahakari, Harion, Sarlahi", "समाचार | समृद्धि सहकारी, हरिवन, सर्लाही", "Read news from Samriddhi Sahakari in Harion, Sarlahi.", "हरिवन, सर्लाहीको समृद्धि सहकारीका समाचार पढ्नुहोस्।"),
            PageContent.KEY_NOTICES: ("Important updates", "महत्त्वपूर्ण अपडेट", "Notices", "सूचनाहरू", "Official notices and announcements published by Samriddhi Sahakari.", "समृद्धि सहकारीद्वारा प्रकाशित आधिकारिक सूचना र घोषणा।", "Notices | Samriddhi Sahakari", "सूचनाहरू | समृद्धि सहकारी", "Read official notices from Samriddhi Sahakari.", "समृद्धि सहकारीका आधिकारिक सूचनाहरू पढ्नुहोस्।"),
            PageContent.KEY_TEAM: ("Governance", "सुशासन", "Our team", "हाम्रो टिम", "Board, supervision committee, and staff details published by the cooperative.", "सहकारीद्वारा प्रकाशित सञ्चालक, लेखा समिति र कर्मचारी विवरण।", "Board and Staff | Samriddhi Sahakari", "सञ्चालक र कर्मचारी | समृद्धि सहकारी", "Meet the authorized team of Samriddhi Sahakari.", "समृद्धि सहकारीको अधिकृत टिमबारे जान्नुहोस्।"),
            PageContent.KEY_BRANCHES: ("Visit us", "हामीलाई भेट्नुहोस्", "Our service centers", "हाम्रा सेवा केन्द्रहरू", "Find office and service-center contact details in Sarlahi.", "सर्लाहीमा कार्यालय र सेवा केन्द्रको सम्पर्क विवरण खोज्नुहोस्।", "Service Centers | Samriddhi Sahakari, Sarlahi", "सेवा केन्द्रहरू | समृद्धि सहकारी, सर्लाही", "Find Samriddhi Sahakari service centers in Sarlahi.", "सर्लाहीमा समृद्धि सहकारीका सेवा केन्द्र खोज्नुहोस्।"),
            PageContent.KEY_CONTACT: ("Get in touch", "सम्पर्कमा रहनुहोस्", "Contact our support", "हाम्रो सहयोगसँग सम्पर्क गर्नुहोस्", "Contact Samriddhi Sahakari for verified general service information.", "प्रमाणित सामान्य सेवा जानकारीका लागि समृद्धि सहकारीसँग सम्पर्क गर्नुहोस्।", "Contact Samriddhi Sahakari | Harion, Sarlahi", "समृद्धि सहकारी सम्पर्क | हरिवन, सर्लाही", "Contact Samriddhi Sahakari in Harion, Sarlahi, Nepal.", "हरिवन, सर्लाही, नेपालमा रहेको समृद्धि सहकारीसँग सम्पर्क गर्नुहोस्।"),
        }
        for key, values in page_defaults.items():
            eyebrow, eyebrow_ne, heading, heading_ne, intro, intro_ne, seo_title, seo_title_ne, seo_description, seo_description_ne = values
            PageContent.objects.get_or_create(
                key=key,
                defaults={
                    "eyebrow": eyebrow,
                    "eyebrow_ne": eyebrow_ne,
                    "heading": heading,
                    "heading_ne": heading_ne,
                    "introduction": intro,
                    "introduction_ne": intro_ne,
                    "seo_title": seo_title,
                    "seo_title_ne": seo_title_ne,
                    "seo_description": seo_description,
                    "seo_description_ne": seo_description_ne,
                },
            )

        benefit_defaults = [
            ("Member guidance", "सदस्य मार्गदर्शन", "Public service information for members.", "सदस्यका लागि सार्वजनिक सेवा जानकारी।", "✦", 1),
            ("Official notices", "आधिकारिक सूचना", "Updates published from the staff CMS.", "व्यवस्थापनबाट प्रकाशित अपडेटहरू।", "◈", 2),
            ("Document access", "कागजात पहुँच", "Approved public forms and documents.", "स्वीकृत सार्वजनिक फारम र कागजात।", "⇩", 3),
            ("Service centers", "सेवा केन्द्र", "Office and service-center contact details.", "कार्यालय र सेवा केन्द्र सम्पर्क विवरण।", "⌖", 4),
            ("Feedback channel", "प्रतिक्रिया माध्यम", "A clear way to send general feedback.", "सामान्य प्रतिक्रिया पठाउने स्पष्ट माध्यम।", "◎", 5),
            ("Bilingual information", "द्विभाषिक जानकारी", "Reviewed English and Nepali public content.", "समीक्षा गरिएको अंग्रेजी र नेपाली सार्वजनिक सामग्री।", "अ", 6),
        ]
        for title, title_ne, description, description_ne, icon, order in benefit_defaults:
            Benefit.objects.get_or_create(
                title=title,
                defaults={
                    "title_ne": title_ne,
                    "description": description,
                    "description_ne": description_ne,
                    "icon": icon,
                    "display_order": order,
                },
            )

        footer_defaults = [
            (FooterLink.GROUP_SERVICES, "Services", "सेवाहरू", "/services/", 1),
            (FooterLink.GROUP_SERVICES, "Downloads", "डाउनलोड", "/downloads/", 2),
            (FooterLink.GROUP_QUICK, "About us", "हाम्रो बारेमा", "/about/", 1),
            (FooterLink.GROUP_QUICK, "Service centers", "सेवा केन्द्रहरू", "/branches/", 2),
            (FooterLink.GROUP_QUICK, "Calendar", "क्यालेन्डर", "/calendar/", 3),
            (FooterLink.GROUP_QUICK, "Contact", "सम्पर्क", "/contact/", 4),
        ]
        for group, label, label_ne, url, order in footer_defaults:
            FooterLink.objects.get_or_create(
                group=group,
                label=label,
                defaults={"label_ne": label_ne, "url": url, "display_order": order},
            )

        self.stdout.write(self.style.SUCCESS("Samriddhi CMS starter structure is ready. Review all public content in /admin/ before launch."))

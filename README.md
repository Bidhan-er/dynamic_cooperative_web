# Samriddhi Sahakari website

A public-information website and private staff content-management panel for **Samriddhi Saving & Credit Cooperative Society Ltd.**, Harion, Sarlahi, Nepal.

It uses Django as the backend. The public design takes functional inspiration from a modern cooperative portal while using Samriddhi’s own branding and editable starter content.

## Public website

- Green, white, and red cooperative theme using the supplied wordmark and seal.
- Responsive English homepage at `/` and Nepali homepage at `/ne/`.
- About, chairman’s message, services, notices, news, galleries, reports, downloads, calendar, team, branches, and contact pages.
- Home-page hero, staff-controlled scheduled home pop-up message, forms/download rail, service shortcuts, benefits, verified-statistics area, feedback form, testimonials, information-officer card, news/notices feeds, and callback request form.
- Searchable public content with pagination for notices, plus a responsive News & updates blog directory with editable topics, image cards, search, and filters.
- Contact details, service-center information, an accessible office-map section with directions, social links, Google Play link, and editable footer links.
- A customer-facing PDF calendar with in-page viewing, Open/Download controls, and a published archive.
- Public gallery albums with an editable title, message, and responsive photo grid.
- A categorized team directory for chairpersons, employees, officers, committees, loan officers, and any other staff-defined group.
- Direct document download support for approved reports and forms.
- No member banking, account balances, transactions, passwords, or financial information collection.

## Staff CMS (`/admin/`)

Authorized staff can manage every public-facing area without editing code:

- Organization profile, contact details, local SEO settings, Google Maps direction/embed URLs, social links, and branding.
- English and Nepali text for pages, services, notices, reports, downloads, calendar publications, branches, team members, news, news categories, gallery albums and captions, home slides, home pop-up messages, benefits, metrics, testimonials, footer links, and service-detail sections.
- Uploaded logos, gallery photos, home pop-up images, notice posters, reports, forms, and other public files.
- Contact, feedback, and callback-request inboxes.

To show a message on the public home page, add a **Home pop-up message** in Admin. Enter its title, body, and optional photo, then turn on **Published**. Set a start time when it should begin and an end time when it should stop; leave the start time empty to show it immediately, or the end time empty to keep it visible until staff unpublish it.

To add an album, open **Galleries** in Admin. Enter the album title and message, choose an optional separate **Album thumbnail** for its public card, then use **Upload photos** to select multiple images in one file-picker action. Save the album; its photos can then be reordered, captioned, or hidden individually. If no separate thumbnail is chosen, the first published photo is used.

To organize the public team page, create a **Team category** first (for example, “Employees”, “Loan officers”, or “सञ्चालक समिति”), then add people in **Team members** and select that category. Only a member’s name is required; photo, post, telephone number, and biography are optional. Categories and people can be ordered and published independently.

Admin Nepali fields accept normal Unicode text. When legacy **Preeti** text is pasted, the CMS converts recognised Preeti content to Unicode Nepali automatically; the **Convert legacy Preeti → Unicode** button is available for other pasted legacy text. The language switcher uses separately reviewed English and Nepali content.

## SEO foundation

- Localized titles, descriptions, canonical URLs, Open Graph/Twitter preview metadata, and English/Nepali `hreflang` links.
- JSON-LD `FinancialService` / local-business structured data using the organization’s editable address, phone, coordinates, and opening hours.
- Semantic headings, meaningful image alternatives, responsive pages, dynamic `robots.txt`, and an XML sitemap at `/sitemap.xml`.
- Local search relevance for phrases such as “Samriddhi Sahakari”, “cooperative in Harion”, “Sarlahi cooperative”, and “saving and credit cooperative in Nepal”, without making unverified “best” claims.

SEO supports discoverability but cannot guarantee a particular Google ranking. Keep the address, phone, service descriptions, opening hours, and Google Business Profile accurate and consistent after launch.

## Preview locally

1. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

2. Prepare the database and approved starter content:

   ```powershell
   python manage.py migrate
   python manage.py seed_site
   ```

3. Create the first authorized staff account:

   ```powershell
   python manage.py createsuperuser
   ```

4. Start the preview:

   ```powershell
   python manage.py runserver
   ```

Open `http://127.0.0.1:8000/` for English, `http://127.0.0.1:8000/ne/` for Nepali, and `http://127.0.0.1:8000/admin/` for staff administration.

## Before public launch

- Review or replace every starter placeholder with approved cooperative information. Add only verified rates, eligibility rules, organizational figures, staff details, documents, and member testimonials.
- Set a secure production secret in `DJANGO_SECRET_KEY`.
- Set `DJANGO_DEBUG=false`, `DJANGO_ALLOWED_HOSTS` to the real domain(s), and `SITE_URL=https://your-real-domain.example` so canonical and sitemap URLs point to the live site.
- Run `python manage.py collectstatic --noinput` when deploying.
- Serve the application behind HTTPS using a production WSGI/ASGI server; do not use `runserver` publicly.
- Configure media/database backups and limit Django-admin access to authorized staff.
- Verify or claim the cooperative’s Google Business Profile and submit `https://your-real-domain.example/sitemap.xml` in Google Search Console after the real domain is live.

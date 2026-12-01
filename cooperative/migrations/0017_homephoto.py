from django.db import migrations, models


def copy_existing_home_slide_photos(apps, schema_editor):
    HomeSlide = apps.get_model("cooperative", "HomeSlide")
    HomePhoto = apps.get_model("cooperative", "HomePhoto")
    for slide in HomeSlide.objects.exclude(image=""):
        HomePhoto.objects.create(
            title=slide.title,
            title_ne=slide.title_ne,
            image=slide.image.name,
            image_alt=slide.image_alt,
            image_alt_ne=slide.image_alt_ne,
            display_order=slide.display_order,
            is_published=slide.is_published,
        )


class Migration(migrations.Migration):
    dependencies = [("cooperative", "0016_page_hero_photos")]

    operations = [
        migrations.CreateModel(
            name="HomePhoto",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("is_published", models.BooleanField(default=True)),
                ("title", models.CharField(blank=True, max_length=180)),
                ("title_ne", models.CharField(blank=True, max_length=180)),
                ("image", models.ImageField(blank=True, upload_to="home-photos/%Y/%m/")),
                ("image_alt", models.CharField(blank=True, max_length=180)),
                ("image_alt_ne", models.CharField(blank=True, max_length=180)),
                ("display_order", models.PositiveIntegerField(default=0)),
            ],
            options={"verbose_name": "Home right-side photo", "verbose_name_plural": "Home right-side photos", "ordering": ("display_order", "created_at")},
        ),
        migrations.RunPython(copy_existing_home_slide_photos, migrations.RunPython.noop),
    ]

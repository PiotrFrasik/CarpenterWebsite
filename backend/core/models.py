import secrets

from django.core.validators import RegexValidator
from django.db import models
from imagekit.models import ImageSpecField
from imagekit.processors import ResizeToFill
from solo.models import SingletonModel


def generate_calendar_token():
    return secrets.token_urlsafe(32)


class SiteConfig(SingletonModel):
    company_name = models.CharField("Nazwa firmy", max_length=100)
    phone = models.CharField("Telefon", max_length=15)
    address = models.CharField("Adres", max_length=100)
    opening_hours = models.CharField("Godziny otwarcia", max_length=150)
    about_title = models.CharField("Nagłówek sekcji „O mnie”", max_length=500)

    nip = models.CharField("NIP", max_length=13, blank=True)
    whatsapp_number = models.CharField(
        "Numer WhatsApp",
        max_length=15,
        validators=[
            RegexValidator(regex=r"^\d{9,15}$"),
        ],
        help_text="Same cyfry z kierunkowym, np. 48600000000.",
    )

    whatsapp_message = models.TextField(
        "Domyślna wiadomość WhatsApp",
        max_length=500,
        help_text="Tekst, który klient zobaczy w WhatsAppie na start rozmowy.",
    )
    about_text = models.TextField("Tekst sekcji „O mnie”")
    materials_text = models.TextField("Materiały")

    email = models.EmailField("E-mail")

    facebook_url = models.URLField("Facebook", blank=True)
    instagram_url = models.URLField("Instagram", blank=True)
    google_maps_url = models.URLField("Link do Google Maps", blank=True)

    class Theme(models.TextChoices):
        LIGHT_BLUE = "a", "A – Jasny błękit"
        POSTER = "b", "B – Plakatowy"
        EDITORIAL = "c", "C – Edytorski"
        SCANDINAVIAN = "d", "D – Skandynawski"
        WARM_SCANDINAVIAN = "e", "E – Ciepły skandynawski"

    theme = models.CharField(
        "Motyw", max_length=1, choices=Theme.choices, default=Theme.POSTER
    )

    demo_mode = models.BooleanField("Tryb demo", default=False)

    hero_image = models.ImageField(
        "Zdjęcie w nagłówku",
        upload_to="site/",
        blank=True,
    )
    hero_webp = ImageSpecField(
        source="hero_image",
        processors=[ResizeToFill(1200, 1500, upscale=False)],
        format="WEBP",
        options={"quality": 85},
    )

    owner_photo = models.ImageField(
        "Zdjęcie właściciela",
        upload_to="site/",
        blank=True,
    )
    owner_photo_webp = ImageSpecField(
        source="owner_photo",
        processors=[ResizeToFill(1200, 1500, upscale=False)],
        format="WEBP",
        options={"quality": 85},
    )

    projects_count = models.CharField(
        "Liczba realizacji",
        max_length=20,
        blank=True,
        help_text="Pokazywana na pasku pod nagłówkiem strony, np. „500+”. Zostaw puste, żeby jej nie pokazywać.",
    )
    warranty_years = models.PositiveSmallIntegerField(
        "Gwarancja (lata)",
        null=True,
        blank=True,
        help_text="Liczba lat gwarancji. Zostaw puste, żeby jej nie pokazywać.",
    )

    # Internal fields below: never add them to the API serializer.
    # Used by the reviews endpoint to fetch Google reviews.
    google_place_id = models.CharField("Google Place ID", blank=True)

    calendar_token = models.CharField(
        "Token kalendarza", unique=True, default=generate_calendar_token
    )

    class Meta:
        verbose_name = "Ustawienia strony"

    def __str__(self):
        return self.company_name or "Ustawienia strony"


class Service(models.Model):
    name = models.CharField("Nazwa", max_length=100)
    description = models.TextField("Opis")
    price_from = models.CharField("Cena od", max_length=50)

    order = models.PositiveIntegerField("Kolejność", default=0)

    is_active = models.BooleanField("Aktywna", default=True)

    class Meta:
        ordering = ["order"]
        verbose_name = "Usługa"
        verbose_name_plural = "Usługi"

    def __str__(self):
        return self.name

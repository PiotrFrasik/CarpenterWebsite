import secrets

from django.core.validators import RegexValidator
from django.db import models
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
        SCANDINAVIAN = "b", "B – Skandynawski"
        EDITORIAL = "c", "C – Edytorski"
        WARM_SCANDINAVIAN = "d", "D – Ciepły skandynawski"
        LIGHT_BLUE = "e", "E – Jasny błękit"
        POSTER = "g", "G – Plakatowy"

    theme = models.CharField(
        "Motyw", max_length=1, choices=Theme.choices, default=Theme.POSTER
    )

    demo_mode = models.BooleanField("Tryb demo", default=False)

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

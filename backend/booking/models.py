from django.core.validators import MinValueValidator
from django.db import models
from solo.models import SingletonModel


class WorkingHours(models.Model):
    class DaysWeek(models.IntegerChoices):
        MONDAY = 0, "Poniedziałek"
        TUESDAY = 1, "Wtorek"
        WEDNESDAY = 2, "Środa"
        THURSDAY = 3, "Czwartek"
        FRIDAY = 4, "Piątek"
        SATURDAY = 5, "Sobota"
        SUNDAY = 6, "Niedziela"

    weekday = models.IntegerField("Dzień tygodnia", choices=DaysWeek.choices)
    start = models.TimeField("Od")
    end = models.TimeField("Do")

    class Meta:
        ordering = ["weekday", "start"]
        verbose_name = "Godziny pracy"
        verbose_name_plural = "Godziny pracy"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(end__gt=models.F("start")),
                name="working_hours_end_after_start",
                violation_error_message="Godzina „Do” musi być po godzinie „Od”.",
            ),
        ]

    def __str__(self):
        return f"{self.get_weekday_display()} {self.start:%H:%M}–{self.end:%H:%M}"


class ScheduleSettings(SingletonModel):
    slot_minutes = models.PositiveSmallIntegerField(
        "Długość pomiaru (min)",
        default=60,
        validators=[MinValueValidator(1)],
    )
    buffer_minutes = models.PositiveSmallIntegerField(
        "Przerwa między pomiarami (min)",
        default=30,
        help_text="Czas na dojazd do kolejnego klienta.",
    )
    days_ahead = models.PositiveSmallIntegerField(
        "Rezerwacja do przodu (dni)",
        default=14,
        validators=[MinValueValidator(1)],
    )
    min_days_ahead = models.PositiveSmallIntegerField(
        "Najwcześniejszy termin (dni od dziś)",
        default=1,
        help_text="0 = ten sam dzień, 1 = od jutra, 2 = od pojutrza.",
    )

    class Meta:
        verbose_name = "Ustawienia terminów"

    def __str__(self):
        return "Ustawienia terminów"


class BlockedDay(models.Model):
    date = models.DateField("Data", unique=True)
    reason = models.CharField(
        "Powód", max_length=100, blank=True, help_text="Widoczne tylko w adminie."
    )

    class Meta:
        ordering = ["date"]
        verbose_name = "Dzień wolny"
        verbose_name_plural = "Dni wolne"

    def __str__(self):
        return f"{self.date:%d.%m.%Y}"


class Inquiry(models.Model):
    class Category(models.TextChoices):
        KITCHEN = "kitchen", "Kuchnia"
        WARDROBES = "wardrobes", "Szafa / zabudowa"
        STAIRS = "stairs", "Schody"
        OTHER = "other", "Inne"

    class Status(models.TextChoices):
        NEW = "new", "Nowe"
        CONTACTED = "contacted", "Skontaktowano"
        MEASURED = "measured", "Po pomiarze"
        CLOSED = "closed", "Zamknięte"

    name = models.CharField("Imię", max_length=100)
    phone = models.CharField("Telefon", max_length=20)
    email = models.EmailField("E-mail", blank=True)
    town = models.CharField("Miejscowość", max_length=100, blank=True)
    category = models.CharField(
        "Rodzaj zlecenia", max_length=20, choices=Category.choices
    )
    description = models.TextField("Opis / wymiary", blank=True)
    slot_start = models.DateTimeField("Termin pomiaru", null=True, blank=True)
    gdpr_consent = models.BooleanField("Zgoda RODO", default=False)
    status = models.CharField(
        "Status", max_length=20, choices=Status.choices, default=Status.NEW
    )
    created_at = models.DateTimeField("Wysłano", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Zgłoszenie"
        verbose_name_plural = "Zgłoszenia"
        constraints = [
            models.UniqueConstraint(
                fields=["slot_start"],
                condition=~models.Q(status="closed"),
                name="unique_active_slot_start",
                violation_error_message="Ten termin jest już zajęty.",
            ),
        ]

    def __str__(self):
        return f"{self.name} – {self.get_category_display()}"

from django.db import models
from imagekit.models import ImageSpecField
from imagekit.processors import ResizeToFit


class Project(models.Model):
    class Category(models.TextChoices):
        KITCHEN = "kitchen", "Kuchnie"
        WARDROBES = "wardrobes", "Szafy"
        STAIRS = "stairs", "Schody"
        OTHER = "other", "Inne"

    title = models.CharField("Tytuł", max_length=200)
    category = models.CharField("Kategoria", max_length=20, choices=Category.choices)
    material = models.CharField("Materiał", max_length=100, blank=True)
    order = models.PositiveIntegerField("Kolejność", default=0)
    is_published = models.BooleanField("Opublikowana", default=True)
    created_at = models.DateTimeField("Dodano", auto_now_add=True)

    class Meta:
        ordering = ["order", "-created_at"]
        verbose_name = "Realizacja"
        verbose_name_plural = "Realizacje"

    def __str__(self):
        return self.title


class ProjectImage(models.Model):
    project = models.ForeignKey(
        Project,
        on_delete=models.CASCADE,
        related_name="images",
        verbose_name="Realizacja",
    )
    image = models.ImageField("Zdjęcie", upload_to="projects/")
    alt = models.CharField(
        "Opis zdjęcia",
        max_length=200,
        blank=True,
        help_text="Krótki opis dla osób niewidomych. Puste = tytuł realizacji.",
    )
    order = models.PositiveIntegerField("Kolejność", default=0)

    # Wersje WebP generowane automatycznie z `image`. Nie są polami w bazie
    # (brak migracji), pliki trafiają do media/CACHE/ przy pierwszym użyciu.
    thumb = ImageSpecField(
        source="image",
        processors=[ResizeToFit(800, 800)],
        format="WEBP",
        options={"quality": 80},
    )
    full = ImageSpecField(
        source="image",
        processors=[ResizeToFit(1920, 1920)],
        format="WEBP",
        options={"quality": 80},
    )

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "Zdjęcie"
        verbose_name_plural = "Zdjęcia"

    def __str__(self):
        return f"{self.project} #{self.order}"

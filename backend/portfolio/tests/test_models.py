import io

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from portfolio.models import Project, ProjectImage


def make_image(name="photo.jpg", size=(2000, 1500)):
    buffer = io.BytesIO()
    Image.new("RGB", size, "brown").save(buffer, format="JPEG")
    return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/jpeg")


@pytest.mark.django_db
def test_projects_sorted_by_order():
    Project.objects.create(
        title="Custom kitchen",
        category=Project.Category.KITCHEN,
        material="Solid oak",
        order=2,
    )
    Project.objects.create(
        title="Built-in wardrobe",
        category=Project.Category.WARDROBES,
        material="Natural veneer",
        order=1,
    )

    titles = list(Project.objects.values_list("title", flat=True))

    assert titles == ["Built-in wardrobe", "Custom kitchen"]


@pytest.mark.django_db
def test_project_images_sorted_by_order():
    project = Project.objects.create(
        title="Built-in wardrobe",
        category=Project.Category.WARDROBES,
        material="Natural veneer",
    )

    ProjectImage.objects.create(
        project=project,
        image=make_image("second.jpg"),
        order=2,
    )
    ProjectImage.objects.create(
        project=project,
        image=make_image("first.jpg"),
        order=1,
    )

    images = list(project.images.all())

    assert [image.order for image in images] == [1, 2]


@pytest.mark.django_db
def test_deleting_project_deletes_photos():
    project = Project.objects.create(
        title="Built-in wardrobe",
        category=Project.Category.WARDROBES,
        material="Natural veneer",
    )

    ProjectImage.objects.create(
        project=project,
        image=make_image("photo.jpg"),
        order=2,
    )

    # Check if image existing
    assert ProjectImage.objects.count() == 1

    project.delete()
    assert ProjectImage.objects.count() == 0


@pytest.mark.django_db
def test_thumb_is_webp_and_max_800px():
    project = Project.objects.create(
        title="Custom kitchen",
        category=Project.Category.KITCHEN,
    )
    photo = ProjectImage.objects.create(
        project=project, image=make_image(size=(2000, 1500))
    )

    # Generates a WebP file
    with Image.open(photo.thumb.path) as thumb:
        assert thumb.format == "WEBP"
        assert thumb.size == (800, 600)

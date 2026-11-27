from django.urls import reverse

from portfolio.models import Project, ProjectImage

from .test_models import make_image


def test_projects_only_published_returns_200(client, db):
    Project.objects.create(
        title="Published project",
        category=Project.Category.KITCHEN,
        is_published=True,
    )
    Project.objects.create(
        title="Unpublished project",
        category=Project.Category.WARDROBES,
        is_published=False,
    )

    response = client.get(reverse("projects"))

    assert response.status_code == 200
    titles = [project["title"] for project in response.json()]
    assert titles == ["Published project"]


def test_projects_filter_by_category_returns_200(client, db):
    Project.objects.create(
        title="Project_kitchen",
        category=Project.Category.KITCHEN,
        is_published=True,
    )
    Project.objects.create(
        title="Project_wardrobes",
        category=Project.Category.WARDROBES,
        is_published=True,
    )

    response = client.get(reverse("projects"), {"category": "kitchen"})

    assert response.status_code == 200
    titles = [project["title"] for project in response.json()]
    assert titles == ["Project_kitchen"]


def test_projects_empty_alt_uses_title_returns_200(client, db):
    title = "Published project"

    project = Project.objects.create(
        title=title,
        category=Project.Category.KITCHEN,
        is_published=True,
    )

    ProjectImage.objects.create(project=project, image=make_image("first.jpg"), order=1)

    response = client.get(reverse("projects"))

    # Empty alt falls back to the project title.
    assert response.status_code == 200
    assert response.json()[0]["images"][0]["alt"] == title


def test_projects_image_has_thumb_full_and_alt_returns_200(client, db):
    project = Project.objects.create(title="Kitchen", category=Project.Category.KITCHEN)
    ProjectImage.objects.create(project=project, image=make_image("photo.jpg"))

    response = client.get(reverse("projects"))

    assert response.status_code == 200
    image = response.json()[0]["images"][0]
    assert set(image) == {"thumb", "full", "alt"}
    assert image["thumb"].endswith(".webp")

import io

import pytest
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image


# conftest.py in the project root is loaded by pytest automatically, so this
# autouse fixture applies to every test in every app.
@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    # Uploaded photos and thumbnails go to a temporary directory, not media/.
    settings.MEDIA_ROOT = tmp_path
    # imagekit remembers generated files in the cache; reset it between tests.
    cache.clear()


# Returns a function, so a test can make several photos with its own names.
@pytest.fixture
def make_image():
    def _make_image(name="photo.jpg", size=(2000, 1500)):
        buffer = io.BytesIO()
        Image.new("RGB", size, "brown").save(buffer, format="JPEG")
        return SimpleUploadedFile(name, buffer.getvalue(), content_type="image/jpeg")

    return _make_image

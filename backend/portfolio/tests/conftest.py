import pytest
from django.core.cache import cache


# conftest.py is loaded by pytest automatically, so this autouse fixture
# applies to every test in this folder (test_models.py and test_api.py).
@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    # Uploaded photos and thumbnails go to a temporary directory, not media/.
    settings.MEDIA_ROOT = tmp_path
    # imagekit remembers generated files in the cache; reset it between tests.
    cache.clear()

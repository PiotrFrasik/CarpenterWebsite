"""End-to-end tests: the real frontend in a browser, talking to the real API.

The browser opens http://site.test/pracownia-stolarska/, a made-up address
answered by Playwright itself, like nginx on the server: files come from
frontend/, while api/ and media/ go to Django's live_server (test database)
without the sub-path. Serving under a sub-path also checks that the frontend
uses no absolute "/api/..." paths. No extra server is needed.

The browser is the Edge installed on Windows, so nothing extra to download.
Skip these tests with: uv run pytest --ignore=e2e
"""

from pathlib import Path
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import sync_playwright

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
SITE_ORIGIN = "http://site.test"
BASE_PATH = "/pracownia-stolarska/"
SITE_URL = SITE_ORIGIN + BASE_PATH
BACKEND_PREFIXES = ("api/", "media/")


@pytest.fixture(scope="module")
def browser():
    with pytest.MonkeyPatch.context() as patch, sync_playwright() as playwright:
        # Playwright's sync API runs an asyncio loop in this thread, and Django
        # refuses database queries from such a thread. Fine in tests; undone
        # when the browser closes, so other test modules keep the check.
        patch.setenv("DJANGO_ALLOW_ASYNC_UNSAFE", "true")
        browser = playwright.chromium.launch(channel="msedge")
        yield browser
        browser.close()


@pytest.fixture
def page(browser, live_server, transactional_db):
    context = browser.new_context(locale="pl-PL", timezone_id="Europe/Warsaw")
    context.route(f"{SITE_ORIGIN}/**", lambda route: serve(route, live_server.url))
    page = context.new_page()
    # An uncaught JS error fails the test, even if the page looked fine.
    js_errors = []
    page.on("pageerror", lambda error: js_errors.append(error))
    yield page
    context.close()
    assert not js_errors


def serve(route, django_url):
    url = urlsplit(route.request.url)
    if not url.path.startswith(BASE_PATH):
        # Outside the site, e.g. an absolute "/api/..." path in the frontend.
        route.fulfill(status=404)
        return

    path = url.path.removeprefix(BASE_PATH)
    if path.startswith(BACKEND_PREFIXES):
        query = f"?{url.query}" if url.query else ""
        # Same method, headers and body (multipart too), only the address changes.
        route.fulfill(response=route.fetch(url=f"{django_url}/{path}{query}"))
        return

    file = (FRONTEND_DIR / path).resolve()
    if file.is_dir():
        file = file / "index.html"
    if file.is_relative_to(FRONTEND_DIR) and file.is_file():
        route.fulfill(path=file)
    else:
        route.fulfill(status=404)

"""End-to-end tests: the real frontend in a browser, talking to the real API.

The browser opens http://site.test/, a made-up address answered by Playwright
itself: files come from frontend/, /api/ and /media/ go to Django's
live_server (test database). The page and the API share one address, like
behind nginx in production, and no extra server is needed.

The browser is the Edge installed on Windows, so nothing extra to download.
Skip these tests with: uv run pytest --ignore=e2e
"""

from pathlib import Path
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import sync_playwright

FRONTEND_DIR = Path(__file__).resolve().parents[2] / "frontend"
SITE_URL = "http://site.test"
BACKEND_PREFIXES = ("/api/", "/media/")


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
    context.route(f"{SITE_URL}/**", lambda route: serve(route, live_server.url))
    page = context.new_page()
    # An uncaught JS error fails the test, even if the page looked fine.
    js_errors = []
    page.on("pageerror", lambda error: js_errors.append(error))
    yield page
    context.close()
    assert not js_errors


def serve(route, django_url):
    url = urlsplit(route.request.url)
    if url.path.startswith(BACKEND_PREFIXES):
        query = f"?{url.query}" if url.query else ""
        # Same method, headers and body (multipart too), only the address changes.
        route.fulfill(response=route.fetch(url=django_url + url.path + query))
        return

    file = (FRONTEND_DIR / url.path.lstrip("/")).resolve()
    if file.is_dir():
        file = file / "index.html"
    if file.is_relative_to(FRONTEND_DIR) and file.is_file():
        route.fulfill(path=file)
    else:
        route.fulfill(status=404)

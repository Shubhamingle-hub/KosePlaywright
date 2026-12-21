from playwright.sync_api import Page

def test_google_open(page: Page):
    """Smoke scenario: The browser can open Google's homepage.

    Given a fresh browser page
    When Google is opened
    Then the page title contains "Google"

    This is a browser smoke test, not a KoseApp end-to-end scenario.
    """
    page.goto("https://www.google.com")
    print("Page Title:", page.title())
    assert "Google" in page.title()
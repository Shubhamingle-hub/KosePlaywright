from playwright.sync_api import Page

def test_google_open(page: Page):
    page.goto("https://www.google.com")
    print("Page Title:", page.title())
    assert "Google" in page.title()
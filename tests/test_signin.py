from playwright.sync_api import Page, expect
from pages.koseapp_login_page import LoginPage


def test_signin_flow(page: Page):
    login_page = LoginPage(page)
    login_page.goto()
    login_page.login("sneha.injapuri@koseapp.com", "Sneha@12345")

    # ✅ Assert post-login UI
    expect(page.locator("nav")).to_be_visible(timeout=60000)
    expect(page.get_by_role("link", name="Buy").first).to_be_visible(timeout=60000)
    expect(page.get_by_role("link", name="Rent").first).to_be_visible(timeout=60000)
    expect(page.get_by_role("link", name="Sell").first).to_be_visible(timeout=60000)

    # ✅ Assert profile name appears after login
    login_page.assert_profile_name_visible()

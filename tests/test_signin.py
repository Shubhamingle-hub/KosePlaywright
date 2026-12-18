import re
from playwright.sync_api import Page, expect
from pages.koseapp_login_page import LoginPage
from config import EMAIL, PASSWORD


def test_signin_flow(page: Page):
    login_page = LoginPage(page)
    login_page.goto()
    login_page.login(EMAIL, PASSWORD)

    # ✅ Assert post-login UI
    expect(page.locator("nav")).to_be_visible(timeout=60000)
    expect(page.get_by_role("link", name="Buy").first).to_be_visible(timeout=60000)
    expect(page.get_by_role("link", name="Rent").first).to_be_visible(timeout=60000)
    expect(page.get_by_role("link", name="Sell").first).to_be_visible(timeout=60000)

    # ✅ Assert profile name appears after login
    login_page.assert_profile_name_visible()


def test_signin_rejects_invalid_password(page: Page):
    login_page = LoginPage(page)
    login_page.goto()
    login_page.enter_email(EMAIL)
    login_page.enter_password(f"{PASSWORD}-invalid")
    login_page.click_accessaccount()

    expect(page.get_by_text(re.compile(r"incorrect|invalid|wrong|not match", re.I)).first).to_be_visible(
        timeout=30000
    )
    expect(page).to_have_url(re.compile(r"/signin(?:[?#].*)?$"), timeout=30000)
    expect(login_page.email_input).to_be_visible()

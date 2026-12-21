import re
import pytest
from playwright.sync_api import Page, expect
from config import DEV_URL, TEST_URL, EMAIL, PASSWORD


@pytest.fixture(scope="session")
def base_url():
    return TEST_URL


@pytest.fixture(autouse=True)
def allow_app_geolocation(context):
    context.set_geolocation({"latitude": 32.7767, "longitude": -96.7970})
    for app_url in (TEST_URL, DEV_URL):
        context.grant_permissions(["geolocation"], origin=app_url.rstrip("/"))


@pytest.fixture
def logged_in_page(page: Page):
    page.set_viewport_size({"width": 1500, "height": 900})

    page.goto(TEST_URL.rstrip("/") + "/signin")
    page.wait_for_load_state("domcontentloaded")

    email_input = page.locator("input[type='email'], input[placeholder='Email ID']").first
    expect(email_input).to_be_visible(timeout=40000)
    password_input = page.locator("input[type='password'], input[placeholder='Password']").first
    expect(password_input).to_be_visible(timeout=40000)
    email_input.fill(EMAIL)
    password_input.fill(PASSWORD)

    access_btn = page.get_by_role(
        "button", name=re.compile(r"continue with email|access your account", re.I)
    ).first
    expect(access_btn).to_be_visible(timeout=20000)
    access_btn.evaluate("(button) => button.click()")

    # Wait until the login modal disappears
    expect(email_input).not_to_be_visible(timeout=60000)

    # Wait for the page to finish rendering
    page.wait_for_load_state("domcontentloaded")

    # Verify successful login
    expect(page.locator("nav")).to_be_visible(timeout=60000)

    return page


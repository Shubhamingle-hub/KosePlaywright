import re
import pytest
from playwright.sync_api import Locator, Page, expect
from config import TEST_URL, EMAIL, PASSWORD


@pytest.fixture(scope="session")
def base_url():
    return TEST_URL


@pytest.fixture(autouse=True)
def allow_app_geolocation(context):
    context.set_geolocation({"latitude": 32.7767, "longitude": -96.7970})
    context.grant_permissions(["geolocation"])


@pytest.fixture(autouse=True)
def dismiss_feedback_popup(page: Page):
    """Dismiss the optional feedback prompt when it blocks a test interaction."""
    feedback_prompt = page.get_by_text(
        "How was your experience today?", exact=True
    )

    def skip_feedback(_prompt: Locator):
        skip_button = page.get_by_role("button", name="Skip", exact=True)
        expect(skip_button).to_be_visible(timeout=5000)
        skip_button.click()
        expect(feedback_prompt).not_to_be_visible(timeout=5000)

    page.add_locator_handler(feedback_prompt, skip_feedback)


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


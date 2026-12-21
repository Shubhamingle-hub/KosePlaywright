import re
from playwright.sync_api import Page, expect
from config import TEST_URL, EMAIL, PASSWORD


def test_example(page: Page) -> None:
    """Legacy sign-in smoke flow.

    Opens the configured sign-in page, fills the configured account credentials,
    and submits them. This test currently does not assert that login succeeded.
    """
    page.goto(TEST_URL.rstrip("/") + "/signin")
    page.wait_for_load_state("domcontentloaded")

    email_input = page.locator("input[type='email'], input[placeholder='Email ID']").first
    password_input = page.locator("input[type='password'], input[placeholder='Password']").first
    expect(email_input).to_be_visible(timeout=40000)
    expect(password_input).to_be_visible(timeout=40000)

    email_input.fill(EMAIL)
    password_input.fill(PASSWORD)
    page.get_by_role(
        "button", name=re.compile(r"Access Your Account|Continue with Email", re.I)
    ).first.evaluate("(button) => button.click()")
    page.wait_for_timeout(8000)

# def test_google_signin(page: Page) -> None:
#     page.goto("https://test.koseapp.com/")
#     page.get_by_role("button", name="Sign In").click()

#     google_button = page.get_by_role("button", name=re.compile(r"google", re.I))
#     expect(google_button).to_be_visible(timeout=20000)
#     google_button.click()

#     page.wait_for_load_state("domcontentloaded")

#     account_candidates = [
#         page.get_by_role("button", name=re.compile(r"@gmail\.com", re.I)),
#         page.get_by_text(re.compile(r"@gmail\.com", re.I)),
#         page.locator("div").filter(has_text=re.compile(r"@gmail\.com", re.I)).first,
#     ]

#     clicked_account = False
#     for candidate in account_candidates:
#         try:
#             if candidate.is_visible(timeout=5000):
#                 candidate.click()
#                 clicked_account = True
#                 break
#         except Exception:
#             continue

#     if not clicked_account:
#         print("[TEST] No saved Google account was found to click")

#     expect(page).to_have_url(re.compile(r"accounts\.google|google\.com|koseapp", re.I), timeout=30000)


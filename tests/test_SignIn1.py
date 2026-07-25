import re
from playwright.sync_api import Page, expect


def test_example(page: Page) -> None:
    page.goto("https://test.koseapp.com/")
    #page.locator("div").filter(has_text=re.compile(r"^BuyRentHome loansSign In$")).locator("div").click()
    page.get_by_role("button", name="Sign In").click()
    page.get_by_role("textbox", name="Email").click()
    page.get_by_role("textbox", name="Email").fill("sneha.injapuri@koseapp.com")
    page.get_by_role("textbox", name="Password").click()
    page.get_by_role("textbox", name="Password").fill("Sneha@1234")
    page.get_by_role("button", name="Access Your Account").click()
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


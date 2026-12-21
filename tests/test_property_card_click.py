import re
import pytest
from config import TEST_URL, EMAIL, PASSWORD
from pages.koseapp_property_card_page import PropertyCardPage
from playwright.sync_api import expect


def test_property_card_click_scenarios(page):
    """Scenario: Property cards and listing views support key navigation flows.

    Given the homepage is open and the user signs in if prompted
    When liked/recommended sections, Buy/Rent routes, listing views, and a
    property-details card are explored
    Then the available detail links and nearby/recommended sections are checked
    """
    page.set_viewport_size({"width": 1500, "height": 900})
    page.goto(TEST_URL)
    page.wait_for_load_state("domcontentloaded")

    # Sign in if the flow requires a logged-in session for property actions
    signin_button = page.get_by_role("button", name=re.compile(r"Sign In", re.I)).first
    if signin_button.count() > 0:
        signin_button.click()
        page.get_by_placeholder("Email").fill(EMAIL)
        page.get_by_placeholder("Password").fill(PASSWORD)
        page.get_by_role(
            "button",
            name=re.compile(r"Access Your Account|Continue with Email", re.I),
        ).click()
        page.wait_for_load_state("networkidle")

    prop_page = PropertyCardPage(page)

    # 1. Liked listing from home page
    prop_page.assert_liked_listing_visible()

    # 2. Recommended section from home page
    prop_page.assert_recommended_section_visible()

    # 3. Recommended page
    if prop_page.recommended_section.count() > 0:
        prop_page.recommended_section.scroll_into_view_if_needed()
        prop_page.recommended_section.click()
        page.wait_for_load_state("networkidle")
        expect(page.locator("a[href*='/property_v2?']").first).to_be_visible(timeout=30000)

    # 4. Buy/Rent page
    buy_button = page.locator("nav a[href*='propertysearch?type=Buy']").first
    rent_button = page.locator("nav a[href*='propertysearch?type=Rent']").first
    if buy_button.count() > 0:
        buy_button.click()
        page.wait_for_load_state("networkidle")
        expect(page).to_have_url(re.compile(r"type=Buy"), timeout=30000)
        page.go_back()
        page.wait_for_load_state("networkidle")
    if rent_button.count() > 0:
        rent_button.click()
        page.wait_for_load_state("networkidle")
        expect(page).to_have_url(re.compile(r"type=Rent"), timeout=30000)
        page.go_back()
        page.wait_for_load_state("networkidle")

    # 5. Split/Map/Grid views
    prop_page.switch_to_grid()
    prop_page.switch_to_map()
    prop_page.switch_to_split()

    # 6. Recommended list section from property details page
    prop_page.open_first_property_card()
    prop_page.assert_recommended_section_visible()

    # 7. Nearby homes section from property details page
    prop_page.assert_nearby_homes_visible()

import re

import pytest
from playwright.sync_api import expect


def home_count(heading) -> int:
    match = re.search(r"([\d,]+)\s+Homes?", heading.inner_text(), re.I)
    assert match, f"Could not read the property count from: {heading.inner_text()!r}"
    return int(match.group(1).replace(",", ""))


@pytest.mark.parametrize("search_type", ["Buy", "Rent"])
def test_filter_properties(logged_in_page, base_url, search_type):
    """Scenario: Filtering Buy or Rent listings to Condos narrows results.

    Given the user is signed in and listings are available for the selected mode
    When the user selects Condos and applies the property-type filter
    Then the Condos filter is shown, the result count decreases, and a listing remains
    """
    page = logged_in_page
    page.goto(f"{base_url.rstrip('/')}/propertysearch?type={search_type}", wait_until="domcontentloaded")

    heading = page.get_by_role("heading", name=re.compile(r"[\d,]+\s+Homes? Near", re.I)).first
    expect(heading).to_be_visible(timeout=45000)
    before_text = heading.inner_text()
    before_count = home_count(heading)

    property_type_button = page.get_by_role("button", name="Property Type", exact=True)
    expect(property_type_button).to_be_visible()
    property_type_button.click()

    condo_option = page.get_by_text("Condos", exact=True).last
    expect(condo_option).to_be_visible()
    condo_option.click()
    apply_button = page.get_by_role("button", name="Apply", exact=True).first
    expect(apply_button).to_be_visible()
    apply_button.click()

    condo_chip = page.get_by_role("button", name=re.compile(r"Condos", re.I)).first
    expect(condo_chip).to_be_visible()
    expect(heading).not_to_have_text(before_text, timeout=45000)
    after_count = home_count(heading)
    assert after_count < before_count, (
        f"Selecting Condos should narrow {search_type} results; "
        f"count changed from {before_count} to {after_count}"
    )
    expect(page.locator('a[aria-label^="Open property details for"]').first).to_be_visible()


def test_price_filter_with_no_matching_results(page, base_url):
    """Scenario: A price ceiling below all listings produces an empty state.

    Given Buy listings are initially available
    When the user applies a maximum price of one dollar
    Then the app shows its no-properties state and removes all property cards
    """
    page.goto(
        f"{base_url.rstrip('/')}/propertysearch?type=Buy",
        wait_until="domcontentloaded",
    )
    property_cards = page.locator('a[aria-label^="Open property details for"]')
    expect(property_cards.first).to_be_visible(timeout=60000)

    price_button = page.get_by_role("button", name="Price", exact=True)
    expect(price_button).to_be_visible()
    price_button.click()

    page.get_by_placeholder("Max Price").fill("1")
    page.get_by_role("button", name="Apply", exact=True).click()

    expect(page).to_have_url(re.compile(r"maxPrice=1"), timeout=30000)
    empty_results_heading = page.get_by_role(
        "heading", name="No properties found", exact=True
    )
    expect(empty_results_heading).to_be_visible(timeout=45000)
    expect(property_cards).to_have_count(0)

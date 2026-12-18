import re

import pytest
from playwright.sync_api import expect


def home_count(heading) -> int:
    match = re.search(r"([\d,]+)\s+Homes?", heading.inner_text(), re.I)
    assert match, f"Could not read the property count from: {heading.inner_text()!r}"
    return int(match.group(1).replace(",", ""))


@pytest.mark.parametrize("search_type", ["Buy", "Rent"])
def test_filter_properties(logged_in_page, base_url, search_type):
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

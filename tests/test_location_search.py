import re

from playwright.sync_api import expect
from pages.koseapp_location_search_page import LocationSearchPage
from pages.koseapp_home_page import HomePage


def open_buy_search(page, base_url):
    page.goto(
        f"{base_url.rstrip('/')}/propertysearch?type=Buy",
        wait_until="domcontentloaded",
    )
    heading = page.get_by_role(
        "heading",
        name=re.compile(
            r"[\d,]+\s+Homes? Near|No properties found|Something went wrong",
            re.I,
        ),
    ).first
    expect(heading).to_be_visible(timeout=60000)
    search_input = page.locator('input[aria-autocomplete="list"]:visible').first
    expect(search_input).to_be_visible(timeout=15000)
    return heading, search_input


def test_location_search_on_home(logged_in_page):
    """Scenario: Search for Dallas from the homepage.

    Given the user is signed in
    When the location-search helper submits Dallas on the homepage
    Then the helper attempts to detect the resulting search state

    Note: this test currently does not assert the helper's return value.
    """
    page = logged_in_page
    loc_page = LocationSearchPage(page)

    # search from the home page
    print("[TEST] Searching location on home page")
    loc_page.search_on_home("Dallas")
    print("[TEST] Home page location search completed")


def test_location_search_across_sections(logged_in_page):
    """Scenario: Try the Dallas location search across major sections.

    Given the user is signed in
    When Buy, Rent, Sell, Mortgage, Agents, and Why KoseApp are visited in turn
    Then the location-search helper is run for Dallas on each section

    Note: this test currently logs the outcomes but does not assert search results.
    """
    page = logged_in_page
    home = HomePage(page)
    loc_page = LocationSearchPage(page)

    sections = [
        ("Buy", home.click_buy_button),
        ("Rent", home.click_rent_button),
        ("Sell", home.click_sell_button),
        ("Mortgage", home.click_mortgage_button),
        ("Agents", home.click_agents_button),
        ("Why", home.click_why_koseapp_button),
    ]

    for name, action in sections:
        # navigate back to home to ensure consistent start
        page.goto("https://dev.koseapp.com/")
        page.wait_for_load_state("domcontentloaded")
        print(f"[TEST] Navigating to {name} section")
        action()
        print(f"[TEST] Performing location search on {name} page")
        loc_page.search_in_current_page("Dallas")
        print(f"[TEST] Location search on {name} completed")


def test_empty_location_search_keeps_current_results(page, base_url):
    """Scenario: Submitting an empty location does not change the search.

    Given the Buy search page is open
    When the empty location field is submitted
    Then the URL and current result heading remain unchanged
    """
    heading, search_input = open_buy_search(page, base_url)
    initial_url = page.url
    initial_heading = heading.inner_text()

    search_input.fill("")
    search_input.press("Enter")

    expect(page).to_have_url(initial_url)
    expect(heading).to_have_text(initial_heading)


def test_buy_search_selects_location_autocomplete(page, base_url):
    """Scenario: Selecting a Buy-search location suggestion loads that location.

    Given the Buy search page is open
    When the user enters Dallas and selects its autocomplete suggestion
    Then the search reflects Dallas and property results are visible
    """
    page.goto(
        f"{base_url.rstrip('/')}/propertysearch?type=Buy",
        wait_until="domcontentloaded",
    )
    search_input = page.locator('input[aria-autocomplete="list"]:visible').first
    expect(search_input).to_be_visible(timeout=15000)
    search_input.fill("Dallas")

    suggestion = page.get_by_role("option").filter(
        has_text=re.compile(r"Dallas", re.I)
    ).first
    expect(suggestion).to_be_visible(timeout=15000)
    suggestion.click()

    expect(page).to_have_url(
        re.compile(r"(address|location)=.*Dallas", re.I),
        timeout=45000,
    )
    results_heading = page.get_by_role(
        "heading", name=re.compile(r"[\d,]+\s+Homes? Near", re.I)
    ).first
    expect(results_heading).to_be_visible(timeout=45000)
    expect(results_heading).to_contain_text(re.compile("Dallas", re.I))
    expect(page.locator('a[aria-label^="Open property details for"]').first).to_be_visible()


def test_invalid_location_search_does_not_replace_current_results(page, base_url):
    """Scenario: An invalid location does not replace the current search.

    Given the Buy search page is open
    When a location that cannot represent a real place is submitted
    Then the URL and current result heading remain unchanged
    """
    heading, search_input = open_buy_search(page, base_url)
    initial_url = page.url
    initial_heading = heading.inner_text()
    invalid_location = "not-a-real-place-zzqxv-991734"

    search_input.fill(invalid_location)
    expect(search_input).to_have_value(invalid_location)
    search_input.press("Enter")

    expect(page).to_have_url(initial_url)
    expect(heading).to_have_text(initial_heading)

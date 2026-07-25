from pages.koseapp_location_search_page import LocationSearchPage
from pages.koseapp_home_page import HomePage


def test_location_search_on_home(logged_in_page):
    page = logged_in_page
    loc_page = LocationSearchPage(page)

    # search from the home page
    print("[TEST] Searching location on home page")
    loc_page.search_on_home("Dallas")
    print("[TEST] Home page location search completed")


def test_location_search_across_sections(logged_in_page):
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

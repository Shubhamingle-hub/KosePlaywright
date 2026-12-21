from pages.koseapp_home_page import HomePage

def test_homepage_after_login(logged_in_page):
    """Scenario: An authenticated user can explore homepage navigation.

    Given the user is signed in on the homepage
    When the footer and Buy, Rent, Home Loans, Sell, Mortgage, Agents,
    and Why KoseApp navigation are exercised
    Then the corresponding page-object checks and navigation flows complete
    """
    print("[TEST] Starting homepage flow")

    #  Reuse the logged-in page and load HomePage object
    home_page = HomePage(logged_in_page)

    #  Verify footer sections on the home page immediately after login
    print("[TEST] Verifying footer sections on home page after login")
    home_page.verify_footer_sections()


    print("[TEST] Clicking Buy button")
    home_page.click_buy_button()

    print("[TEST] Clicking Rent button")
    home_page.click_rent_button()

    print("[TEST] Checking Home Loans button")
    home_page.is_homeloans_button_visible()

    print("[TEST] Clicking Sell link")
    home_page.click_sell_button()

    print("[TEST] Clicking Mortgage link")
    home_page.click_mortgage_button()

    print("[TEST] Clicking Agents link")
    home_page.click_agents_button()

    print("[TEST] Clicking Why KoseApp link")
    home_page.click_why_koseapp_button()

    print("[TEST] Homepage flow completed")
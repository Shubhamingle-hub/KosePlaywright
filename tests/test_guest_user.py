import pytest
from playwright.sync_api import Page, expect
from pages.koseapp_guest_user_page import GuestUserPage
from config import TEST_URL


@pytest.fixture
def guest_user_page(page: Page):
    """Guest user page fixture - opens home page without login"""
    print("[FIXTURE] Setting up guest user page fixture")
    page.set_viewport_size({"width": 1500, "height": 900})
    
    print("[FIXTURE] Navigating to home page as guest user")
    page.goto(TEST_URL)
    
    print("[FIXTURE] Waiting for home page to load")
    page.wait_for_load_state("domcontentloaded")
    page.wait_for_timeout(2000)
    
    # Close modal if present
    print("[FIXTURE] Checking and closing any modal overlays")
    guest_page = GuestUserPage(page)
    guest_page.close_modal_if_present()
    
    print("[FIXTURE] Guest user page fixture ready")
    return page


def test_guest_user_home_page_journey(guest_user_page):
    """Scenario: A guest explores the homepage and its main calls to action.

    Given the homepage is open without signing in
    When the guest views recommended/liked content and savings sections, and
    follows buyer, seller, agent, vendor, app-download, and partner links
    Then each journey returns to the homepage and the expected sections are checked
    """
    print("\n" + "="*80)
    print("[TEST] Starting guest user home page journey test")
    print("="*80)
    
    guest_page = GuestUserPage(guest_user_page)
    
    # Step 1: Wait for home page to load
    print("\n[TEST] Step 1: Waiting for home page to load")
    guest_page.wait_for_home_page_load()
    
    # Step 2: Verify recommended section with properties loaded
    print("\n[TEST] Step 2: Verifying recommended section")
    guest_page.verify_recommended_section()
    
    # Step 3: Verify like/liked listings section
    print("\n[TEST] Step 3: Verifying like/liked listings section")
    guest_page.verify_like_section()
    
    # Step 4: Scroll down and verify calculations section
    print("\n[TEST] Step 4: Scrolling and verifying calculations section")
    guest_page.scroll_and_verify_calculations()
    
    # Step 5: Scroll home price progress bar
    print("\n[TEST] Step 5: Scrolling home price progress bar")
    guest_page.scroll_home_price_progress_bar()
    
    # Step 6: Click "Get My Exact Savings" button
    print("\n[TEST] Step 6: Clicking 'Get My Exact Savings' button")
    guest_page.click_get_exact_savings_button()
    
    # Step 7: Click "For Buyers" button and return to home page
    print("\n[TEST] Step 7: Testing 'For Buyers' button")
    guest_page.scroll_to_for_buyers_section()
    guest_page.click_for_buyers_button()
    guest_page.return_to_home_page()
    guest_page.verify_home_page_url()
    
    # Step 8: Click "For Sellers" button and return to home page
    print("\n[TEST] Step 8: Testing 'For Sellers' button")
    guest_page.scroll_to_for_buyers_section()
    guest_page.click_for_sellers_button()
    guest_page.return_to_home_page()
    guest_page.verify_home_page_url()
    
    # Step 9: Click "For Agents" button and return to home page
    print("\n[TEST] Step 9: Testing 'For Agents' button")
    guest_page.scroll_to_for_buyers_section()
    guest_page.click_for_agents_button()
    guest_page.return_to_home_page()
    guest_page.verify_home_page_url()
    
    # Step 10: Click "For Vendors" button and return to home page
    print("\n[TEST] Step 10: Testing 'For Vendors' button")
    guest_page.scroll_to_for_buyers_section()
    guest_page.click_for_vendors_button()
    guest_page.return_to_home_page()
    guest_page.verify_home_page_url()
    
    # Step 11: Verify "Your deal in Your pocket" section
    print("\n[TEST] Step 11: Verifying 'Your deal in Your pocket' section")
    guest_page.verify_your_deal_section()
    
    # Step 12: Click "Google Play" button and return to home page
    print("\n[TEST] Step 12: Testing 'Google Play' button")
    guest_page.click_google_play_button()
    guest_page.return_to_home_page()
    guest_page.verify_home_page_url()
    
    # Step 13: Click "App Store" button and return to home page
    print("\n[TEST] Step 13: Testing 'App Store' button")
    guest_page.click_app_store_button()
    guest_page.return_to_home_page()
    guest_page.verify_home_page_url()
    
    # Step 14: Click "Start Closing Today" button and return to home page
    print("\n[TEST] Step 14: Testing 'Start Closing Today' button")
    guest_page.click_start_closing_today_button()
    guest_page.return_to_home_page()
    guest_page.verify_home_page_url()
    
    # Step 15: Click "Join as Koseapp Partner Agent" button and return to home page
    print("\n[TEST] Step 15: Testing 'Join as Koseapp Partner Agent' button")
    guest_page.click_partner_agent_button()
    guest_page.return_to_home_page()
    guest_page.verify_home_page_url()
    
    print("\n" + "="*80)
    print("[TEST] Guest user home page journey test completed successfully!")
    print("="*80 + "\n")


def test_guest_user_recommended_section_only(guest_user_page):
    """Scenario: Recommended listings are available to a guest.

    Given the homepage is open without signing in
    When the guest waits for the homepage content to load
    Then the recommended section helper verifies its listings
    """
    print("\n" + "="*80)
    print("[TEST] Starting quick recommended section test for guest user")
    print("="*80)
    
    guest_page = GuestUserPage(guest_user_page)
    
    print("\n[TEST] Waiting for home page to load")
    guest_page.wait_for_home_page_load()
    
    print("\n[TEST] Verifying recommended section with properties")
    guest_page.verify_recommended_section()
    
    print("\n" + "="*80)
    print("[TEST] Recommended section test completed successfully!")
    print("="*80 + "\n")

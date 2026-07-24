import re
from playwright.sync_api import Page, expect

class HomePage:
    def __init__(self, page: Page):
        self.page = page
        self.buy_button = page.locator("nav a[href='/propertysearch?type=Buy']").first
        self.rent_button = page.locator("nav a[href='/propertysearch?type=Rent']").first
        self.sell_button = page.locator("nav a[href='/sell-page']").first
        self.mortgage_button = page.locator("nav a[href='/mortgage']").first
        self.agents_button = page.locator("nav a[href='/partner']").first
        self.why_koseapp_button = page.locator("nav a[href='/why']").first
        self.homeloans_button = page.locator("nav").locator("a, button").filter(
            has_text=re.compile(r"mortgage|home loans", re.I)
        ).first
        self.follow_us_section = page.locator("text=/follow\\s*us/i").first
        self.disclaimer_section = page.locator("text=/disclaimer|desclamier/i").first

    def click_buy_button(self):
        print("[PAGE] Click Buy button action started")
        self.page.wait_for_selector("nav", timeout=20000)
        self.buy_button.scroll_into_view_if_needed()
        expect(self.buy_button).to_be_visible(timeout=20000)
        expect(self.buy_button).to_be_enabled(timeout=20000)

        self.buy_button.click()
        self.page.wait_for_load_state("domcontentloaded")
        expect(self.page).to_have_url(re.compile("type=Buy"), timeout=40000)
        self.page.wait_for_timeout(2000)
        count_text = self.page.locator("h1").first.text_content()
        print(f"[PAGE] Buy property count visible: {count_text}")
        print("[PAGE] Buy button clicked successfully")

    def click_rent_button(self):
        print("[PAGE] Click Rent button action started")
        self.page.wait_for_selector("nav", timeout=20000)
        self.rent_button.scroll_into_view_if_needed()
        expect(self.rent_button).to_be_visible(timeout=20000)
        expect(self.rent_button).to_be_enabled(timeout=20000)

        self.rent_button.click()
        self.page.wait_for_load_state("domcontentloaded")
        expect(self.page).to_have_url(re.compile("type=Rent"), timeout=40000)
        self.page.wait_for_timeout(2000)
        count_text = self.page.locator("h1").first.text_content()
        print(f"[PAGE] Rent property count visible: {count_text}")
        print("[PAGE] Rent button clicked successfully")

    def click_sell_button(self):
        self.page.wait_for_selector("nav", timeout=20000)
        expect(self.sell_button).to_be_visible(timeout=20000)
        expect(self.sell_button).to_be_enabled(timeout=20000)
        self.sell_button.click()
        self.page.wait_for_load_state("domcontentloaded")
        print("[PAGE] Sell link clicked")

    def click_mortgage_button(self):
        self.page.wait_for_selector("nav", timeout=20000)
        expect(self.mortgage_button).to_be_visible(timeout=20000)
        expect(self.mortgage_button).to_be_enabled(timeout=20000)
        self.mortgage_button.click()
        self.page.wait_for_load_state("domcontentloaded")
        print("[PAGE] Mortgage link clicked")

    def click_agents_button(self):
        self.page.wait_for_selector("nav", timeout=20000)
        expect(self.agents_button).to_be_visible(timeout=20000)
        expect(self.agents_button).to_be_enabled(timeout=20000)
        self.agents_button.click()
        self.page.wait_for_load_state("domcontentloaded")
        print("[PAGE] Agents link clicked")

    def click_why_koseapp_button(self):
        self.page.wait_for_selector("nav", timeout=20000)
        expect(self.why_koseapp_button).to_be_visible(timeout=20000)
        expect(self.why_koseapp_button).to_be_enabled(timeout=20000)
        self.why_koseapp_button.click()
        self.page.wait_for_load_state("domcontentloaded")
        print("[PAGE] Why KoseApp link clicked")

    def verify_home_page_sections(self):
        print("[PAGE] Scrolling through the home page from top to bottom")
        self.page.evaluate("window.scrollTo(0, 0)")
        self.page.wait_for_timeout(1000)

        for offset in [300, 700, 1200, 1800]:
            self.page.evaluate(f"window.scrollTo(0, {offset})")
            self.page.wait_for_timeout(500)

        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        self.page.wait_for_timeout(1000)

       
        recommended_cards = self.page.locator("a[href*='/property_v2?']")
        expect(recommended_cards.first).to_be_visible(timeout=30000)
        recommended_count = recommended_cards.count()
        print(f"[PAGE] Recommended properties visible count: {recommended_count}")
        if recommended_count > 0:
            print("[PAGE] Recommended properties are visible and loaded on the home page")

        liked_heading = self.page.locator("h2, h3, h4, h5, h6").filter(
            has_text=re.compile(r"your liked listings", re.I)
        ).first
        if liked_heading.count() > 0:
            expect(liked_heading).to_be_visible(timeout=30000)
            print("[PAGE] Liked listings are visible and loaded on the home page")
        else:
            print("[PAGE] Liked listings section is not present in the current home page view")

    def verify_footer_sections(self):
        print("[PAGE] Scrolling to bottom to verify Follow Us and Disclaimer sections")
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        self.page.wait_for_timeout(1000)

        self.follow_us_section.scroll_into_view_if_needed()
        expect(self.follow_us_section).to_be_visible(timeout=30000)
        print("[PAGE] Follow Us section is visible at the bottom of the home page")

        self.disclaimer_section.scroll_into_view_if_needed()
        expect(self.disclaimer_section).to_be_visible(timeout=30000)
        print("[PAGE] Disclaimer section is visible at the bottom of the home page")

    def is_homeloans_button_visible(self):
        self.page.wait_for_selector("nav", timeout=20000)
        expect(self.homeloans_button).to_be_visible(timeout=30000)
        expect(self.homeloans_button).to_be_enabled(timeout=20000)
        print("[PAGE] Home Loans button is visible and enabled")

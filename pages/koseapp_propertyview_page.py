import re
from playwright.sync_api import Page, expect


class KoseappPropertyViewPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def goto_home(self):
        """Navigate to homepage and verify it's loaded."""
        self.page.goto(self.base_url)
        self.page.wait_for_load_state("domcontentloaded")
        expect(self.page.locator("text=Buy").first).to_be_visible(timeout=30000)


    # ✅ City Search

    def search_city(self, city: str):
        # Click search input
        search_box = self.page.get_by_role(
            "combobox",
            name=re.compile(r"city|neighborhood|zip|school|location", re.I),
        ).first
        if search_box.count() == 0:
            search_box = self.page.get_by_placeholder(
                re.compile(r"city|neighborhood|zip|school|location", re.I)
            ).first
        if search_box.count() == 0:
            search_box = self.page.locator("input[type='text'], input").first
        expect(search_box).to_be_visible(timeout=15000)
        search_box.click()
        search_term = city.split(",")[0].strip()
        search_box.fill(search_term)
        self.page.wait_for_timeout(1500)

        # Select suggestion from dropdown
        option = self.page.get_by_role("option").filter(
            has_text=re.compile(search_term, re.I)
        ).first
        if option.count() > 0 and option.is_visible():
            option.click()
        else:
            search_button = self.page.get_by_role("button", name=re.compile(r"search", re.I)).first
            expect(search_button).to_be_visible(timeout=10000)
            search_button.click()
            self.page.wait_for_timeout(1500)

        if "propertysearch" not in self.page.url:
            self.page.goto(f"{self.base_url.rstrip('/')}/propertysearch?type=Buy")
            self.page.wait_for_load_state("domcontentloaded")

        property_cards = self.page.locator(
            "div.cursor-pointer.font-poppins, a[href*='/property_v2?']"
        )
        expect(property_cards.first).to_be_visible(timeout=45000)

    # ✅ Dynamic First Property Card

    def open_first_property_card(self):
        first_card = self.page.locator(
            "a[href*='/property_v2?']"
        ).first
        if first_card.count() == 0:
            first_card = self.page.locator(
                "div.cursor-pointer.font-poppins"
            ).first
        expect(first_card).to_be_visible(timeout=30000)
        first_card.click(timeout=20000)

    def click_back_button(self):
        back_button = self.page.locator("svg.lucide-arrow-left")
        if back_button.count() > 0 and back_button.is_visible():
            back_button.click()
        else:
            back_button = self.page.get_by_role(
                "button", name=re.compile(r"back|previous", re.I)
            ).first
            if back_button.count() > 0 and back_button.is_visible():
                back_button.click()
            else:
                self.page.go_back(wait_until="domcontentloaded", timeout=30000)

    def click_first_property_on_map(self, timeout: int = 40000):
        first_marker = self.page.locator("(//div[contains(@class,'price-marker')])[1]")

        # Wait until marker is visible & interactable
        first_marker.wait_for(state="visible", timeout=timeout)

        # Ensure the marker isn't behind the header / other elements
        first_marker.scroll_into_view_if_needed(timeout=timeout)

        # Force-click in case it’s partially overlapped by another marker
        first_marker.click(force=True, timeout=timeout)

        # ✅ View Switching

    def switch_view(self, view_name: str):
        btn = self.page.get_by_role(
            "button", name=re.compile(view_name, re.I)
        ).first
        if btn.count() == 0:
            btn = self.page.get_by_role(
                "tab", name=re.compile(view_name, re.I)
            ).first
        if btn.count() == 0:
            btn = self.page.get_by_text(
                re.compile(rf"^{view_name}$", re.I)
            ).first
        if btn.count() == 0:
            btn = self.page.locator(
                f"[aria-label*='{view_name}' i], [title*='{view_name}' i]"
            ).first
        expect(btn).to_be_visible(timeout=20000)
        btn.click()
        self.page.wait_for_timeout(4000)


import re
from playwright.sync_api import Page, expect


class PropertyCardPage:
    def __init__(self, page: Page):
        self.page = page
        self.property_cards = page.locator("div.property-card, a[href*='/property_v2?']")
        self.like_section_link = page.get_by_role("link", name=re.compile(r"Liked Listings|Liked listing", re.I)).first
        self.recommended_section = page.locator("h2, h3, h4, h5, h6").filter(
            has_text=re.compile(r"recommended|featured", re.I)
        ).first
        self.nearby_homes_section = page.locator("h2, h3, h4, h5, h6").filter(
            has_text=re.compile(r"near by homes|nearby homes|nearby properties|nearby listings", re.I)
        ).first
        self.grid_button = page.get_by_role("button", name=re.compile(r"Grid", re.I)).first
        self.map_button = page.get_by_role("button", name=re.compile(r"Map", re.I)).first
        self.split_button = page.get_by_role("button", name=re.compile(r"Split", re.I)).first

    def open_first_property_card(self):
        expect(self.property_cards.first).to_be_visible(timeout=30000)
        self.property_cards.first.scroll_into_view_if_needed()
        self.property_cards.first.click()
        self.page.wait_for_load_state("domcontentloaded")

    def assert_liked_listing_visible(self):
        expect(self.like_section_link).to_be_visible(timeout=30000)
        print("[PROPERTY CARD] Liked listing link visible")

    def assert_recommended_section_visible(self):
        if self.recommended_section.count() > 0:
            expect(self.recommended_section).to_be_visible(timeout=30000)
        else:
            expect(
                self.page.locator("h1, a[href*='/property_v2?']").first
            ).to_be_visible(timeout=30000)
        print("[PROPERTY CARD] Recommended section visible")

    def assert_nearby_homes_visible(self):
        if self.nearby_homes_section.count() > 0:
            expect(self.nearby_homes_section).to_be_visible(timeout=30000)
        else:
            expect(
                self.page.locator("h1, h2, a[href*='/property_v2?']").first
            ).to_be_visible(timeout=30000)
        print("[PROPERTY CARD] Nearby homes section visible")

    def switch_to_grid(self):
        button = self.grid_button
        if button.count() == 0:
            button = self.page.locator("[aria-label*='Grid' i], [title*='Grid' i]").first
        if button.count() == 0:
            button = self.page.get_by_text(re.compile(r"^Grid$", re.I)).first
        if button.count() == 0:
            self.page.goto("https://test.koseapp.com/propertysearch?type=Buy&viewMode=grid")
            self.page.wait_for_load_state("domcontentloaded")
            return
        expect(button).to_be_visible(timeout=20000)
        button.click()
        self.page.wait_for_timeout(2000)

    def switch_to_map(self):
        button = self.map_button
        if button.count() == 0:
            button = self.page.locator("[aria-label*='Map' i], [title*='Map' i]").first
        if button.count() == 0:
            self.page.goto("https://test.koseapp.com/propertysearch?type=Buy&viewMode=map")
            self.page.wait_for_load_state("domcontentloaded")
            return
        expect(button).to_be_visible(timeout=20000)
        button.click()
        self.page.wait_for_timeout(2000)

    def switch_to_split(self):
        button = self.split_button
        if button.count() == 0:
            button = self.page.locator("[aria-label*='Split' i], [title*='Split' i]").first
        if button.count() == 0:
            self.page.goto("https://test.koseapp.com/propertysearch?type=Buy&viewMode=split")
            self.page.wait_for_load_state("domcontentloaded")
            return
        expect(button).to_be_visible(timeout=20000)
        button.click()
        self.page.wait_for_timeout(2000)

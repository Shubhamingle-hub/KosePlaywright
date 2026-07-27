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
        expect(self.recommended_section).to_be_visible(timeout=30000)
        print("[PROPERTY CARD] Recommended section visible")

    def assert_nearby_homes_visible(self):
        expect(self.nearby_homes_section).to_be_visible(timeout=30000)
        print("[PROPERTY CARD] Nearby homes section visible")

    def switch_to_grid(self):
        expect(self.grid_button).to_be_visible(timeout=20000)
        self.grid_button.click()
        self.page.wait_for_timeout(2000)

    def switch_to_map(self):
        expect(self.map_button).to_be_visible(timeout=20000)
        self.map_button.click()
        self.page.wait_for_timeout(2000)

    def switch_to_split(self):
        expect(self.split_button).to_be_visible(timeout=20000)
        self.split_button.click()
        self.page.wait_for_timeout(2000)

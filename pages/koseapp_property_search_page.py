import re

from playwright.sync_api import Page, expect


class KoseappPropertySearchPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.results_heading = page.get_by_role(
            "heading",
            name=re.compile(r"[\d,]+\s+Homes?\s+Near|No properties found", re.I),
        ).first
        self.property_cards = page.locator(
            'a[aria-label^="Open property details for"]'
        )

    def open_buy_search(self):
        self.page.goto(
            f"{self.base_url}/propertysearch?type=Buy",
            wait_until="domcontentloaded",
        )
        expect(self.results_heading).to_be_visible(timeout=60000)
        expect(self.property_cards.first).to_be_visible(timeout=60000)

    def result_count(self) -> int:
        heading = self.results_heading.inner_text()
        match = re.search(r"([\d,]+)\s+Homes?", heading, re.I)
        assert match, f"Could not read the property count from: {heading!r}"
        return int(match.group(1).replace(",", ""))

    def open_filters(self):
        filters_button = self.page.get_by_role(
            "button", name="More Filters", exact=True
        )
        expect(filters_button).to_be_visible()
        filters_button.click()

        dialog = self.page.get_by_role("dialog")
        expect(dialog).to_be_visible()
        return dialog

    def apply_condo_bed_bath_filters(self):
        dialog = self.open_filters()
        dialog.get_by_role("button", name="Condos", exact=True).click()
        two_plus_buttons = dialog.get_by_role(
            "button", name="2+", exact=True
        )
        two_plus_buttons.nth(0).click()
        two_plus_buttons.nth(1).click()
        dialog.get_by_role("button", name="Apply", exact=True).click()
        expect(dialog).not_to_be_visible(timeout=15000)

    def reset_filters(self):
        dialog = self.open_filters()
        dialog.get_by_role("button", name="Reset all filters", exact=True).click()
        dialog.get_by_role("button", name="Apply", exact=True).click()
        expect(dialog).not_to_be_visible(timeout=15000)

    def sort_by(self, label: str):
        sort_button = self.page.get_by_role(
            "button", name=re.compile(r"^Sort:")
        )
        expect(sort_button).to_be_visible()
        sort_button.click()
        self.page.get_by_role("button", name=label, exact=True).click()
        self.page.wait_for_load_state("networkidle", timeout=15000)
        expect(sort_button).to_contain_text(label, timeout=15000)

    def visible_non_boosted_prices(self) -> list[int]:
        listings = self.page.locator("h6").evaluate_all(
            r"""headings => headings.map(heading => {
              const label = heading.innerText.trim();
              if (!/^\$[\d,]+$/.test(label)) return null;
              let card = heading.parentElement;
              while (
                card &&
                !card.querySelector('a[aria-label^="Open property details for"]')
              ) {
                card = card.parentElement;
              }
              if (!card) return null;
              return {
                price: label.replace(/[^\d]/g, ""),
                boosted: /\bBoosted\b/.test(card.innerText)
              };
            }).filter(Boolean)"""
        )
        prices = [
            int(listing["price"])
            for listing in listings
            if not listing["boosted"]
        ]
        assert len(prices) >= 2, f"Expected multiple visible listing prices, got {prices}"
        return prices

    def go_to_page_two(self):
        pagination = self.page.get_by_role(
            "navigation", name="Property listings pagination"
        )
        expect(pagination).to_be_visible()
        first_listing = self.property_cards.first.get_attribute("href")
        pagination.get_by_role("button", name="Next page").click()
        expect(self.page).to_have_url(re.compile(r"[?&]page=2(?:&|$)"), timeout=30000)
        expect(self.property_cards.first).to_be_visible(timeout=45000)
        return first_listing, self.property_cards.first.get_attribute("href")

    def request_save_search(self):
        self.page.get_by_role("button", name="Save Search", exact=True).first.click()
        sign_in_heading = self.page.get_by_role(
            "heading", name="Welcome Back", exact=True
        )
        expect(sign_in_heading).to_be_visible(timeout=15000)
        expect(
            self.page.get_by_role("button", name="Continue with Email", exact=True)
        ).to_be_visible()

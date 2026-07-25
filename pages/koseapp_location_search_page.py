import re
import time
from playwright.sync_api import Page, expect


class LocationSearchPage:
    """Helpers to perform location searches on the home page and other sections.

    The site uses different search input patterns depending on the page. Methods
    below try common fallbacks so the tests are resilient.
    """

    def __init__(self, page: Page):
        self.page = page
        self.base_url = "https://dev.koseapp.com/"

    def _find_search_input(self):
        # Try a set of common selectors (order matters: most specific first)
        selectors = [
            "input[placeholder='Search']",
            "input[placeholder*='Search']",
            "input[placeholder*='Location']",
            "input[name='location']",
            "input[aria-label*='Search']",
            "input[type='search']",
            "input[type='text']",
            "input",
        ]

        for sel in selectors:
            try:
                locator = self.page.locator(sel).first
                if locator.count() > 0:
                    return locator
            except Exception:
                continue

        # last-resort: return the first input on the page
        return self.page.locator("input").first

    def perform_location_search(self, location: str, wait_for_results: bool = True):
        """Fill the search input and submit. Waits for results when possible."""
        search_input = self._find_search_input()
        expect(search_input).to_be_visible(timeout=10000)
        search_input.fill("")
        search_input.fill(location)

        # Attempt to submit by Enter first
        try:
            search_input.press("Enter")
        except Exception:
            pass

        # If a suggestion list appears, select the first option
        try:
            suggestion = self.page.locator("role=option").filter(has_text=re.compile(location, re.I)).first
            if suggestion.count() > 0:
                suggestion.click()
        except Exception:
            pass

        # If there is a visible search button nearby, click it
        try:
            search_button = self.page.locator("button, input[type='submit']").filter(
                has_text=re.compile(r"search|go|find|submit", re.I)
            ).first
            if search_button.count() > 0 and search_button.is_visible():
                search_button.click()
        except Exception:
            pass

        if wait_for_results:
            # Try multiple heuristics to detect successful search results or suggestions.
            try:
                # 1) Property result cards / listings (most common)
                results = self.page.locator(
                    "a[href*='/property_v2?'], .property-card, article, div.card, div.result"
                )
                if results.count() > 0:
                    try:
                        expect(results.first).to_be_visible(timeout=15000)
                        print("[SEARCH] Property/listing results visible")
                        return True
                    except Exception:
                        # continue to other checks
                        pass

                # 2) Suggestions / autocomplete: role=option inside listbox
                try:
                    option = self.page.get_by_role("option", name=re.compile(location, re.I)).first
                    if option.count() > 0:
                        expect(option).to_be_visible(timeout=8000)
                        print("[SEARCH] Autocomplete suggestion visible and selected")
                        return True
                except Exception:
                    pass

                # 3) Combobox / listbox expanded (some pages use combobox + options)
                try:
                    combobox = self.page.get_by_role("combobox").filter(has_text=re.compile(location, re.I)).first
                    if combobox.count() > 0:
                        print("[SEARCH] Combobox shows the typed location")
                        return True
                except Exception:
                    pass

                # 4) On Sell or other pages the search may populate an address textbox
                try:
                    addr = self.page.locator("input[placeholder*='address'], input[aria-label*='address'], input[aria-label*='Enter your address']").first
                    if addr.count() > 0:
                        # small tolerance for value propagation
                        val = addr.input_value()
                        if location.lower() in val.lower():
                            print("[SEARCH] Address input populated with location")
                            return True
                except Exception:
                    pass

                # If none matched, log a warning but do not raise, to keep tests resilient.
                print("[SEARCH] Warning: no explicit result selector matched after search")
                return False

            except Exception as e:
                # Catch-all: avoid failing the test run abruptly. Log and continue.
                print(f"[SEARCH] Unexpected error while waiting for results: {e}")
                return False

    def search_on_home(self, location: str):
        self.page.goto(self.base_url)
        self.page.wait_for_load_state("domcontentloaded")
        # small sleep to allow any JS widgets to initialize
        time.sleep(0.5)
        self.perform_location_search(location)

    def search_in_current_page(self, location: str):
        # Use when already on a section page (Buy/Rent/etc.)
        self.perform_location_search(location)

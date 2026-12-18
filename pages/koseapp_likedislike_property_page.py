import re
from playwright.sync_api import expect, Page


class LikedislikePropertyPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.property_cards = page.locator("div.cursor-pointer.font-poppins")

    def open_property_search(self):
        self.page.goto(
            f"{self.base_url}/propertysearch?location=Dallas%2C%20TX&type=Buy",
            wait_until="domcontentloaded",
        )
        expect(self.property_cards.first).to_be_visible(timeout=45000)

    def toggle_reaction(self, index: int, reaction: str):
        if reaction not in {"up", "down"}:
            raise ValueError(f"Unsupported property reaction: {reaction}")
        card = self.property_cards.nth(index)
        expect(card).to_be_visible()
        button = card.locator(f"svg.lucide-thumbs-{reaction}").locator("xpath=..")
        expect(button).to_be_visible()
        address = card.evaluate(
            "element => element.querySelector('a[aria-label^=\"Open property details for\"]')?.getAttribute('aria-label')"
        )
        address = str(address or "").replace("Open property details for ", "", 1)
        expect(button).to_be_enabled()
        was_selected = "bg-kose_teal" in (button.get_attribute("class") or "")
        button.click()
        if was_selected:
            expect(button).not_to_have_class(re.compile(r".*bg-kose_teal.*"))
        else:
            expect(button).to_have_class(re.compile(r".*bg-kose_teal.*"))
        return {"address": address, "reaction": reaction, "was_selected": was_selected}

    def restore_reaction(self, state: dict):
        address = str(state["address"] or "")
        if not address:
            raise AssertionError("Could not identify the listing to restore its reaction")
        self.open_property_search()
        card = self.property_cards.filter(has_text=address.split(",")[0]).first
        expect(card).to_be_visible()
        button = card.locator(f"svg.lucide-thumbs-{state['reaction']}").locator("xpath=..")
        is_selected = "bg-kose_teal" in (button.get_attribute("class") or "")
        if is_selected != state["was_selected"]:
            button.click()
            if state["was_selected"]:
                expect(button).to_have_class(re.compile(r".*bg-kose_teal.*"))
            else:
                expect(button).not_to_have_class(re.compile(r".*bg-kose_teal.*"))

    def open_liked_listings(self):
        self.page.goto(f"{self.base_url}/profile/liked-listings")
        expect(self.page).to_have_url(re.compile(r"/profile/liked-listings(?:[/?#]|$)"))
        expect(self.page.get_by_role("heading", name="Liked Listings", exact=True)).to_be_visible()

    def open_disliked_listings(self):
        self.page.goto(f"{self.base_url}/profile/disliked-listings")
        expect(self.page).to_have_url(re.compile(r"/profile/disliked-listings(?:[/?#]|$)"))
        expect(self.page.get_by_role("heading", name="Disliked Listings", exact=True)).to_be_visible()
import re
from playwright.sync_api import Page, expect


class AppointmentsPage:
    def __init__(self, page: Page, base_url: str = "https://dev.koseapp.com/"):
        self.page = page
        self.base_url = base_url.rstrip("/")

    def goto_appointments(self):
        self.page.goto(f"{self.base_url}/profile/appointments")
        expect(self.page).to_have_url(re.compile(r"/profile/appointments(?:[/?#]|$)"))
        expect(self.page.get_by_role("heading", name="My Appointments", exact=True)).to_be_visible(timeout=15000)

    def _appointment_cards(self):
        cards = self.page.locator("main div.font-poppins.cursor-pointer")
        expect(cards.first).to_be_visible(timeout=15000)
        return cards

    def verify_statuses(self):
        statuses = ("Pending", "Missed", "Cancelled", "Completed")
        results = {status: 0 for status in statuses}
        cards = self._appointment_cards()
        for index in range(cards.count()):
            text = cards.nth(index).inner_text()
            for status in statuses:
                pattern = r"\bcancelled\b|\bcanceled\b" if status == "Cancelled" else rf"\b{status}\b"
                if re.search(pattern, text, re.I):
                    results[status] += 1
        return results

    def verify_appointment_types(self):
        types = {"In-Person": 0, "Video": 0, "Video Chat": 0, "Virtual": 0}
        cards = self._appointment_cards()
        for index in range(cards.count()):
            text = cards.nth(index).inner_text()
            if re.search(r"in[- ]?person", text, re.I):
                types["In-Person"] += 1
            if re.search(r"\bvideo\b", text, re.I):
                types["Video"] += 1
            if re.search(r"video\s+chat", text, re.I):
                types["Video Chat"] += 1
            if re.search(r"\bvirtual\b", text, re.I):
                types["Virtual"] += 1
        return types

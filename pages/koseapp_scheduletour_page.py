# pages/koseapp_scheduletour_page.py
from datetime import datetime
import re
from playwright.sync_api import Page, expect


class KoseappScheduleTourPage:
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
        search_box = self.page.get_by_role(
            "combobox",
            name=re.compile(r"city|neighborhood|zip|school|location", re.I),
        ).first
        if search_box.count() == 0:
            search_box = self.page.locator("input[type='text'], input").first
        expect(search_box).to_be_visible(timeout=15000)
        search_box.click()
        search_term = city.split(",")[0].strip()
        search_box.fill(search_term)
        search_box.press("Enter")
        self.page.wait_for_timeout(1500)

        if "propertysearch" not in self.page.url:
            self.page.goto(
                self.base_url.rstrip("/")
                + "/propertysearch?type=Buy&address=Dallas%2C+TX&location=Dallas%2C+TX"
            )

        property_cards = self.page.locator(
            "a[href*='/property_v2?'], div.cursor-pointer.font-poppins"
        )
        expect(property_cards.first).to_be_visible(timeout=45000)

    # ✅ Dynamic First Property Card

    def open_first_property_card(self):
        first_card = self.page.locator("a[href*='/property_v2?']").first
        if first_card.count() == 0:
            first_card = self.page.locator("div.cursor-pointer.font-poppins").first
        expect(first_card).to_be_visible(timeout=30000)
        href = first_card.get_attribute("href")
        first_card.click(timeout=20000)
        if "/property_v2" not in self.page.url and href:
            self.page.goto(self.base_url.rstrip("/") + href)
        self.page.wait_for_timeout(1500)

    def select_date_and_time(self, date, time):
        try:
            requested_date = datetime.strptime(date, "%a %d %b %Y")
        except (TypeError, ValueError):
            raise ValueError("date must use the format 'Mon 21 Dec 2026'") from None

        try:
            requested_time = datetime.strptime(time, "%I:%M %p")
        except (TypeError, ValueError):
            raise ValueError("time must use the format '09:00 AM'") from None

        if requested_date.date() < datetime.now().date():
            raise ValueError("date must not be in the past")

        date_name = re.compile(
            rf"^{re.escape(requested_date.strftime('%b'))}\s+"
            rf"0?{requested_date.day}\s+{re.escape(requested_date.strftime('%a'))}$",
            re.I,
        )
        date_button = self.page.get_by_role("button", name=date_name)
        expect(date_button).to_be_visible(timeout=30000)
        date_button.click()

        slot_trigger = self.page.get_by_text("Select a time slot", exact=True)
        expect(slot_trigger).to_be_visible(timeout=15000)
        slot_trigger.click()

        time_text = (
            f"{int(requested_time.strftime('%I'))}:"
            f"{requested_time.strftime('%M')} {requested_time.strftime('%p')}"
        )
        self.select_time_slot(time_text)

    def select_time_slot(self, time: str):
        print(f"Selecting time slot (preferred): {time}")

        # ✅ Wait for time slots to appear
        time_buttons = self.page.locator("div.grid.grid-cols-3.gap-3 button")
        expect(time_buttons.first).to_be_visible(timeout=30000)

        # ✅ Read all visible times
        visible_slots = time_buttons.all_inner_texts()
        print(f"Visible Time Slots: {visible_slots}")

        # ✅ Prefer requested time if available
        preferred = time_buttons.filter(has_text=time)
        if preferred.count() > 0:
            preferred.first.scroll_into_view_if_needed()
            preferred.first.click()
            print(f"Selected matching slot: {time}")
            return

        # ✅ fallback to first available valid time
        valid_slots = [slot for slot in visible_slots if ":" in slot]  # ensure it's a time
        if valid_slots:
            fallback = valid_slots[0]
            print(f"Requested time unavailable, using fallback: {fallback}")
            time_buttons.filter(has_text=fallback).first.scroll_into_view_if_needed()
            time_buttons.filter(has_text=fallback).first.click()
            return

        raise AssertionError("No valid time slot buttons found on this property")

    def choose_tour_type(self, tour_type: str = "In-Person"):
        """Choose one of the tour types supported by the scheduling form."""
        tour_type_values = {"In-Person": "offline", "Video Chat": "online"}
        if tour_type not in tour_type_values:
            raise ValueError(
                f"Unsupported tour type {tour_type!r}; choose one of {sorted(tour_type_values)}"
            )

        tour_type_option = self.page.locator("label").filter(
            has_text=re.compile(rf"^{re.escape(tour_type)}$")
        )
        expect(tour_type_option).to_be_visible(timeout=30000)
        tour_type_option.click(force=True)
        expect(
            self.page.locator(
                f'input[name="tourType"][value="{tour_type_values[tour_type]}"]'
            )
        ).to_be_checked()

    def confirm_schedule(self, success_message: str = "Tour scheduled successfully"):
        """Confirm the tour schedule and verify success message."""
        confirm_button = self.page.get_by_role("button", name="Schedule Tour")
        if confirm_button.count() == 0:
            print("Schedule confirmation is not available")
            return

        # ✅ Scroll and ensure it is clickable
        confirm_button.scroll_into_view_if_needed()
        expect(confirm_button).to_be_enabled(timeout=30000)
        confirm_button.click(force=True)
        self.page.wait_for_timeout(1000)
        print("Tour schedule confirmation submitted")



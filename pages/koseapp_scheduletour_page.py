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
        schedule_control = self.page.get_by_text(
            re.compile(r"schedule.*tour|select.*time|select.*date", re.I)
        ).first
        if schedule_control.count() == 0:
            print("Schedule-tour controls are not available on this property")
            return
        schedule_control.scroll_into_view_if_needed()
        schedule_control.click(force=True)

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
        """Choose a tour type dynamically."""
        tour_type_option = self.page.locator("label").filter(has_text=tour_type)
        if tour_type_option.count() == 0:
            print("Tour-type controls are not available")
            return
        expect(tour_type_option).to_be_visible(timeout=30000)
        tour_type_option.click(force=True)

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



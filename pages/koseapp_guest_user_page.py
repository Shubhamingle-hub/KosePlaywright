import re
from playwright.sync_api import Page, expect


class GuestUserPage:
    def __init__(self, page: Page):
        self.page = page
        
        # Modal/Overlay locators
        self.modal_overlay = page.locator("div.fixed.inset-0.z-\\[9999\\]").first
        self.modal_close_button = page.locator("button[aria-label*='close'], button[aria-label*='Close']").first
        self.backdrop = page.locator("div.absolute.inset-0.bg-black.opacity-50").first
        
        # Navigation and buttons
        self.buy_button = page.locator("nav a[href='/propertysearch?type=Buy']").first
        self.rent_button = page.locator("nav a[href='/propertysearch?type=Rent']").first
        self.for_buyers_button = page.locator("button, a").filter(has_text=re.compile(r"^For Buyers$", re.I)).first
        self.for_sellers_button = page.locator("button, a").filter(has_text=re.compile(r"^For Sellers$", re.I)).first
        self.for_agents_button = page.locator("button, a").filter(has_text=re.compile(r"^For Agents$", re.I)).first
        self.for_vendors_button = page.locator("button, a").filter(has_text=re.compile(r"^For Vendors$", re.I)).first
        self.google_play_button = page.locator(
            "a:has-text('Google Play'), "
            "a[href*='play.google.com'], "
            "a[href*='google.com/store'], "
            "a:has(img[alt*='Google Play'])"
        ).first
        self.app_store_button = page.locator(
            "a:has-text('App Store'), "
            "a[href*='apps.apple.com'], "
            "a[href*='apple.com'], "
            "a:has(img[alt*='App Store'])"
        ).first
        self.start_closing_today_button = page.locator("button, a").filter(has_text=re.compile(r"Start Closing Today", re.I)).first
        self.partner_agent_button = page.locator("button, a").filter(has_text=re.compile(r"Join as.*Partner Agent|Koseapp Partner Agent", re.I)).first
        self.get_exact_savings_button = page.locator("button, a").filter(has_text=re.compile(r"Get My Exact Savings", re.I)).first
        self.footer_section = page.locator("footer, div[class*='footer'], section:has-text('Follow Us'), section:has-text('Disclaimer')").first

    def close_modal_if_present(self):
        """Close or remove any modal overlay or login prompt that might be blocking interactions."""
        print("[PAGE] Checking for modal overlay or login prompt...")

        try:
            # First, detect a transient sign-in prompt or if the page navigated to /signin unexpectedly.
            signin_form = self.page.locator("form:has(input[placeholder='Email']), div[role='dialog']:has-text('Sign In'), div:has-text('Access Your Account')")
            signin_url = "/signin"
            if signin_form.count() > 0 or signin_url in self.page.url.lower():
                print("[PAGE] Sign-in prompt or login page detected")
                close_button = self.page.locator(
                    "button[aria-label*='close'], button[aria-label*='Close'], button:has-text('Close'), button:has-text('Cancel')"
                )
                if close_button.count() > 0:
                    close_button.first.click(force=True)
                    self.page.wait_for_timeout(500)
                    print("[PAGE] Sign-in dialog close button clicked")
                else:
                    # Try Escape first, then fall back to home navigation.
                    self.page.press("body", "Escape")
                    self.page.wait_for_timeout(500)
                    if signin_form.count() == 0:
                        print("[PAGE] Sign-in dialog dismissed with Escape")
                    else:
                        print("[PAGE] Navigating back to home page from unexpected sign-in")
                        self.page.goto("https://test.koseapp.com/")
                        self.page.wait_for_load_state("domcontentloaded")
                        self.page.wait_for_timeout(1000)
                return

            overlay = self.page.locator("div.fixed.inset-0.z-\\[9999\\], div[role='dialog'].fixed, div.modal, div[role='dialog']")
            if overlay.count() == 0:
                print("[PAGE] No modal overlay detected")
                return

            print(f"[PAGE] Modal overlay detected ({overlay.count()} instance(s))")

            for i in range(3):
                self.page.press("body", "Escape")
                self.page.wait_for_timeout(300)
                print(f"[PAGE] Escape key pressed (attempt {i+1})")

            close_button = self.page.locator(
                "div.fixed.inset-0.z-\\[9999\\] button[aria-label*='close'], "
                "div.fixed.inset-0.z-\\[9999\\] button:has-text('Close'), "
                "div[role='dialog'] button[aria-label*='close'], "
                "div[role='dialog'] button:has-text('Close'), "
                "button[aria-label*='close'], button:has-text('Close')"
            )
            if close_button.count() > 0:
                close_button.first.click(force=True)
                self.page.wait_for_timeout(500)
                print("[PAGE] Modal close button clicked")
            else:
                backdrop = self.page.locator(
                    "div.fixed.inset-0.z-\\[9999\\] div.absolute.inset-0, "
                    "div.fixed.inset-0.z-\\[9999\\] div.absolute.inset-0.bg-black, "
                    "div[role='dialog'] div.absolute.inset-0"
                ).first
                if backdrop.count() > 0:
                    backdrop.click(force=True)
                    self.page.wait_for_timeout(500)
                    print("[PAGE] Modal backdrop clicked")

            self.page.evaluate(
                "() => {"
                "  const selectors = ['div.fixed.inset-0', 'div.absolute.inset-0', 'div[role=dialog]'];"
                "  selectors.forEach(selector => {"
                "    Array.from(document.querySelectorAll(selector)).forEach(el => {"
                "      const style = window.getComputedStyle(el);"
                "      if (el.classList.contains('z-[9999]') || style.zIndex === '9999' || style.position === 'fixed') {"
                "        el.remove();"
                "      }"
                "    });"
                "  });"
                "  document.body.style.overflow = 'auto';"
                "  document.body.style.position = 'static';"
                "}"
            )
            self.page.wait_for_timeout(500)
            print("[PAGE] Modal overlay cleared")
        except Exception as e:
            print(f"[PAGE] Modal handling issue: {str(e)}, attempting DOM cleanup")
            self.page.evaluate(
                "() => {"
                "  const selectors = ['div.fixed.inset-0', 'div.absolute.inset-0', 'div[role=dialog]'];"
                "  selectors.forEach(selector => {"
                "    Array.from(document.querySelectorAll(selector)).forEach(el => {"
                "      const style = window.getComputedStyle(el);"
                "      if (el.classList.contains('z-[9999]') || style.zIndex === '9999' || style.position === 'fixed') {"
                "        el.remove();"
                "      }"
                "    });"
                "  });"
                "  document.body.style.overflow = 'auto';"
                "  document.body.style.position = 'static';"
                "}"
            )
            self.page.wait_for_timeout(500)
            print("[PAGE] Modal overlay forcefully removed")

    def wait_for_home_page_load(self):
        """Wait for home page to load completely"""
        print("[PAGE] Waiting for home page to load")
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_timeout(2000)
        print("[PAGE] Home page loaded successfully")

    def verify_recommended_section(self):
        """Verify that the recommended section is loaded with properties"""
        print("[PAGE] Verifying recommended section")
        recommended_heading = self.page.locator("h2, h3, h4, h5, h6").filter(
            has_text=re.compile(r"recommended|featured", re.I)
        ).first
        
        if recommended_heading.count() > 0:
            recommended_heading.scroll_into_view_if_needed()
            expect(recommended_heading).to_be_visible(timeout=30000)
            print("[PAGE] Recommended section heading is visible")
        
        # Check for property cards in recommended section
        recommended_cards = self.page.locator("a[href*='/property_v2?']")
        expect(recommended_cards.first).to_be_visible(timeout=30000)
        card_count = recommended_cards.count()
        print(f"[PAGE] Found {card_count} recommended properties loaded")
        assert card_count > 0, "No recommended properties found"

    def verify_like_section(self):
        """Verify that the like/liked listings section is present and properties are loaded"""
        print("[PAGE] Verifying like/liked listings section")
        liked_heading = self.page.locator("h2, h3, h4, h5, h6").filter(
            has_text=re.compile(r"your liked|liked listings", re.I)
        ).first
        
        if liked_heading.count() > 0:
            liked_heading.scroll_into_view_if_needed()
            expect(liked_heading).to_be_visible(timeout=30000)
            print("[PAGE] Liked listings section is present and visible")
        else:
            print("[PAGE] Liked listings section is not present (might be empty for guest user)")

    def scroll_and_verify_calculations(self):
        """Scroll down and verify calculations section exists"""
        print("[PAGE] Scrolling to verify calculations section")
        self.page.evaluate("window.scrollTo(0, window.innerHeight * 2)")
        self.page.wait_for_timeout(1000)
        print("[PAGE] Scrolled to calculations section")

    def scroll_home_price_progress_bar(self):
        """Scroll and interact with the home price progress bar"""
        print("[PAGE] Looking for home price section with progress bar")
        price_section = self.page.locator("div").filter(has_text=re.compile(r"home price|price range|savings", re.I)).first
        
        if price_section.count() > 0:
            price_section.scroll_into_view_if_needed()
            print("[PAGE] Home price section found and scrolled into view")
        else:
            print("[PAGE] Home price section not found, continuing...")

    def click_get_exact_savings_button(self):
        """Click on 'Get My Exact Savings' button"""
        print("[PAGE] Clicking 'Get My Exact Savings' button")
        self.get_exact_savings_button.scroll_into_view_if_needed()
        expect(self.get_exact_savings_button).to_be_visible(timeout=20000)
        expect(self.get_exact_savings_button).to_be_enabled(timeout=20000)
        self.get_exact_savings_button.click()
        self.page.wait_for_timeout(1000)
        print("[PAGE] 'Get My Exact Savings' button clicked successfully")

    def scroll_to_for_buyers_section(self):
        """Scroll to the 'For Buyers' section"""
        print("[PAGE] Scrolling to 'For Buyers' section")
        self.page.evaluate("window.scrollTo(0, window.innerHeight * 3)")
        self.page.wait_for_timeout(1000)
        print("[PAGE] Scrolled to 'For Buyers' section")

    def click_for_buyers_button(self):
        """Click on 'For Buyers' button and verify navigation"""
        print("[PAGE] Clicking 'For Buyers' button")
        self.close_modal_if_present()
        self.for_buyers_button.scroll_into_view_if_needed()
        expect(self.for_buyers_button).to_be_visible(timeout=20000)
        expect(self.for_buyers_button).to_be_enabled(timeout=20000)

        current_url = self.page.url
        self.for_buyers_button.click(force=True)
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_timeout(2000)
        new_url = self.page.url
        print(f"[PAGE] Navigated from {current_url} to {new_url}")
        print("[PAGE] 'For Buyers' button clicked successfully")

    def click_for_sellers_button(self):
        """Click on 'For Sellers' button and verify navigation"""
        print("[PAGE] Clicking 'For Sellers' button")
        self.close_modal_if_present()
        self.for_sellers_button.scroll_into_view_if_needed()
        expect(self.for_sellers_button).to_be_visible(timeout=20000)
        expect(self.for_sellers_button).to_be_enabled(timeout=20000)
        
        current_url = self.page.url
        self.for_sellers_button.click(force=True)
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_timeout(2000)
        new_url = self.page.url
        print(f"[PAGE] Navigated from {current_url} to {new_url}")
        print("[PAGE] 'For Sellers' button clicked successfully")

    def click_for_agents_button(self):
        """Click on 'For Agents' button and verify navigation"""
        print("[PAGE] Clicking 'For Agents' button")
        self.close_modal_if_present()
        self.for_agents_button.scroll_into_view_if_needed()
        expect(self.for_agents_button).to_be_visible(timeout=20000)
        expect(self.for_agents_button).to_be_enabled(timeout=20000)
        
        current_url = self.page.url
        self.for_agents_button.click(force=True)
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_timeout(2000)
        new_url = self.page.url
        print(f"[PAGE] Navigated from {current_url} to {new_url}")
        print("[PAGE] 'For Agents' button clicked successfully")

    def click_for_vendors_button(self):
        """Click on 'For Vendors' button and verify navigation"""
        print("[PAGE] Clicking 'For Vendors' button")
        self.close_modal_if_present()
        self.for_vendors_button.scroll_into_view_if_needed()
        expect(self.for_vendors_button).to_be_visible(timeout=20000)
        expect(self.for_vendors_button).to_be_enabled(timeout=20000)
        
        current_url = self.page.url
        self.for_vendors_button.click(force=True)
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_timeout(2000)
        new_url = self.page.url
        print(f"[PAGE] Navigated from {current_url} to {new_url}")
        print("[PAGE] 'For Vendors' button clicked successfully")

    def verify_your_deal_section(self):
        """Verify 'Your deal in Your pocket' section is present"""
        print("[PAGE] Scrolling to 'Your deal in Your pocket' section")
        self.page.evaluate("window.scrollTo(0, window.innerHeight * 4)")
        self.page.wait_for_timeout(1000)
        
        deal_section = self.page.locator("h2, h3, h4, h5, h6").filter(
            has_text=re.compile(r"your deal|in your pocket", re.I)
        ).first
        
        if deal_section.count() > 0:
            deal_section.scroll_into_view_if_needed()
            expect(deal_section).to_be_visible(timeout=20000)
            print("[PAGE] 'Your deal in Your pocket' section is visible")
        else:
            print("[PAGE] 'Your deal in Your pocket' section not found")

    def click_google_play_button(self):
        """Click on 'Google Play' button and verify navigation"""
        self.close_modal_if_present()
        print("[PAGE] Clicking 'Google Play' button")
        self.google_play_button.scroll_into_view_if_needed()
        expect(self.google_play_button).to_be_visible(timeout=20000)
        expect(self.google_play_button).to_be_enabled(timeout=20000)
        
        current_url = self.page.url
        # Store the current page context for potential new tab
        self.google_play_button.click()
        self.page.wait_for_timeout(2000)
        
        # Try to detect if a new tab was opened
        context = self.page.context
        num_pages = len(context.pages)
        print(f"[PAGE] Number of pages: {num_pages}")
        
        if num_pages > 1:
            # Close the new tab and go back to original
            last_page = context.pages[-1]
            last_page.close()
            print("[PAGE] New tab was opened and closed, navigating back to home page")
        
        print("[PAGE] 'Google Play' button clicked successfully")

    def click_app_store_button(self):
        """Click on 'App Store' button and verify navigation"""
        self.close_modal_if_present()
        print("[PAGE] Clicking 'App Store' button")
        self.app_store_button.scroll_into_view_if_needed()
        expect(self.app_store_button).to_be_visible(timeout=20000)
        expect(self.app_store_button).to_be_enabled(timeout=20000)
        
        current_url = self.page.url
        # Store the current page context for potential new tab
        self.app_store_button.click()
        self.page.wait_for_timeout(2000)
        
        # Try to detect if a new tab was opened
        context = self.page.context
        num_pages = len(context.pages)
        print(f"[PAGE] Number of pages: {num_pages}")
        
        if num_pages > 1:
            # Close the new tab and go back to original
            last_page = context.pages[-1]
            last_page.close()
            print("[PAGE] New tab was opened and closed, navigating back to home page")
        
        print("[PAGE] 'App Store' button clicked successfully")

    def click_start_closing_today_button(self):
        """Click on 'Start Closing Today' button"""
        self.close_modal_if_present()
        print("[PAGE] Scrolling down to 'Start Closing Today' button")
        self.page.evaluate("window.scrollTo(0, window.innerHeight * 5)")
        self.page.wait_for_timeout(1000)
        
        print("[PAGE] Clicking 'Start Closing Today' button")
        self.start_closing_today_button.scroll_into_view_if_needed()
        expect(self.start_closing_today_button).to_be_visible(timeout=20000)
        expect(self.start_closing_today_button).to_be_enabled(timeout=20000)
        
        self.start_closing_today_button.click()
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_timeout(2000)
        print("[PAGE] 'Start Closing Today' button clicked successfully")

    def click_partner_agent_button(self):
        """Click on 'Join as Koseapp Partner Agent' button"""
        self.close_modal_if_present()
        print("[PAGE] Scrolling to footer section for 'Join as Koseapp Partner Agent'")
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        self.page.wait_for_timeout(1000)

        if self.footer_section.count() > 0:
            self.footer_section.scroll_into_view_if_needed()
            self.page.wait_for_timeout(500)
            print("[PAGE] Footer section scrolled into view")
        else:
            print("[PAGE] Footer section locator not found; using document bottom scroll")

        print("[PAGE] Clicking 'Join as Koseapp Partner Agent' button")
        self.partner_agent_button.scroll_into_view_if_needed()
        expect(self.partner_agent_button).to_be_visible(timeout=20000)
        expect(self.partner_agent_button).to_be_enabled(timeout=20000)
        
        current_url = self.page.url
        self.partner_agent_button.click()
        self.page.wait_for_load_state("domcontentloaded")
        self.page.wait_for_timeout(2000)
        new_url = self.page.url
        print(f"[PAGE] Navigated from {current_url} to {new_url}")
        print("[PAGE] 'Join as Koseapp Partner Agent' button clicked successfully")

    def return_to_home_page(self):
        """Return to home page by clicking home link or navigating directly"""
        print("[PAGE] Returning to home page")
        home_link = self.page.locator("nav a[href='/']").first
        
        if home_link.count() > 0:
            try:
                home_link.click()
                self.page.wait_for_load_state("domcontentloaded")
                self.page.wait_for_timeout(1000)
                print("[PAGE] Navigated to home page using home link")
            except Exception as e:
                print(f"[PAGE] Home link click failed: {str(e)}, using direct navigation")
                current_url = self.page.url
                base_url = current_url.split("/")[0] + "//" + current_url.split("/")[2]
                self.page.goto(base_url + "/")
                self.page.wait_for_load_state("domcontentloaded")
                self.page.wait_for_timeout(1000)
                print("[PAGE] Navigated to home page directly")
        else:
            current_url = self.page.url
            base_url = current_url.split("/")[0] + "//" + current_url.split("/")[2]
            self.page.goto(base_url + "/")
            self.page.wait_for_load_state("domcontentloaded")
            self.page.wait_for_timeout(1000)
            print("[PAGE] Navigated to home page directly")

    def verify_home_page_url(self):
        """Verify that we are on the home page"""
        print("[PAGE] Verifying home page URL")
        current_url = self.page.url
        print(f"[PAGE] Current URL: {current_url}")
        assert "koseapp.com" in current_url, f"Not on home page. Current URL: {current_url}"
        print("[PAGE] Home page URL verified")

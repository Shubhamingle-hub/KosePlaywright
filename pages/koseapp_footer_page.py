import re
from playwright.sync_api import Page, expect


class FooterPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def goto_home(self):
        """Navigate to homepage and verify it's loaded."""
        self.page.goto(self.base_url)
        self.page.wait_for_load_state("domcontentloaded")
        expect(self.page.locator("text=Buy").first).to_be_visible(timeout=30000)

    def verify_footer_links(self):
        """Scroll to and verify the standard footer section."""
        self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        self.page.wait_for_timeout(1000)

        footer = self.page.locator("footer").first
        if footer.count() > 0:
            expect(footer).to_be_visible(timeout=30000)
        else:
            expect(
                self.page.get_by_text(re.compile(r"follow us|disclaimer", re.I)).first
            ).to_be_visible(timeout=30000)
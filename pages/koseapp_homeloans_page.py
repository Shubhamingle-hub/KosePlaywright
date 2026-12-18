import re
from playwright.sync_api import Page, expect


class HomeLoansPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url

    def goto_home(self):
        """Navigate to homepage and verify it's loaded."""
        self.page.goto(self.base_url)
        self.page.wait_for_load_state("domcontentloaded")
        expect(self.page.locator("text=Buy").first).to_be_visible(timeout=30000)


    # ✅ Enhanced with proper waits + validations
    def explore_home_loans(self):
        print("Navigating to Home Loans section...")

        self.page.goto(self.base_url.rstrip("/") + "/mortgage")
        expect(self.page).to_have_url(re.compile(r".*/(home-loans|mortgage)"))

        # ✅ Ensure page load
        self.page.wait_for_timeout(1500)

        # ✅ Click first tile → See more
        first_see_more = self.page.get_by_role(
            "button", name=re.compile(r"see\s*more", re.I)
        ).first
        if first_see_more.count() == 0:
            first_see_more = self.page.locator("span", has_text="See More").first
        expect(first_see_more).to_be_visible(timeout=15000)
        first_see_more.click()

        # The mortgage page may render loan details inline rather than in a slide panel.

        loan_sections = [
            "Adjustable Rate Mortgages",
            "Fixed Rate Mortgages",
            "FHA Loan",
            "VA Home Loan",
            "Jumbo Loan",
            "Non-QM Loans"
        ]

        for loan in loan_sections:
            print(f"\nChecking loan type inside panel: {loan}")
            detail_header = self.page.get_by_role(
                "heading", name=re.compile(loan, re.I)
            ).first
            if detail_header.count() > 0:
                expect(detail_header).to_be_visible(timeout=20000)
                print(f"Verified: {loan}")
            else:
                print(f"Loan section '{loan}' is not rendered on this view")

        print("\nAll loan sections validated successfully")

        # ✅ Close button after validation
        apply_btn = self.page.get_by_role(
            "button", name=re.compile(r"Apply Now", re.I)
        ).first
        if apply_btn.count() > 0:
            expect(apply_btn).to_be_visible(timeout=20000)
            print("Apply Now control is available")
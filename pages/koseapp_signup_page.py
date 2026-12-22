import re

from playwright.sync_api import Page, expect


class SignupPage:
    def __init__(self, page: Page, base_url: str):
        self.page = page
        self.base_url = base_url.rstrip("/")
        self.first_name_input = page.get_by_placeholder("First Name", exact=True)
        self.last_name_input = page.get_by_placeholder("Last Name", exact=True)
        self.phone_input = page.get_by_placeholder("123 456 7890", exact=True)
        self.email_input = page.get_by_placeholder("Email ID", exact=True)
        self.password_input = page.get_by_placeholder("Password", exact=True)
        self.confirm_password_input = page.get_by_placeholder(
            "Confirm Password", exact=True
        )
        self.create_account_button = page.get_by_role(
            "button", name="Create Account", exact=True
        )
        self.otp_consent_checkbox = page.get_by_role(
            "checkbox", name=re.compile(r"one-time passcodes", re.I)
        )
        self.otp_consent_label = page.get_by_text(
            re.compile(r"consent to receive one-time passcodes", re.I)
        )
        self.account_updates_checkbox = page.get_by_role(
            "checkbox", name=re.compile(r"account updates and security alerts", re.I)
        )
        self.terms_checkbox = page.get_by_role(
            "checkbox", name=re.compile(r"accept KoseApp's Terms of Service", re.I)
        )
        self.terms_label = page.get_by_text(
            re.compile(r"I accept KoseApp's")
        )
        self.signin_link = page.get_by_role("link", name="Sign In", exact=True)
        self.google_signup_button = page.get_by_role(
            "button", name="Continue with Google", exact=True
        )

    def goto(self):
        self.page.goto(f"{self.base_url}/signup", wait_until="domcontentloaded")
        expect(
            self.page.get_by_role("heading", name="Create an account", exact=True)
        ).to_be_visible(timeout=30000)

    def consent_to_verification_codes(self):
        self.otp_consent_label.click()
        expect(self.otp_consent_checkbox).to_be_checked()

    def accept_terms(self):
        self.terms_label.click()
        expect(self.terms_checkbox).to_be_checked()

    def start_google_signup(self):
        expect(self.google_signup_button).to_be_visible()
        self.google_signup_button.click()
        expect(self.page).to_have_url(
            re.compile(r"^https://accounts\.google\.com/"), timeout=30000
        )
        expect(
            self.page.get_by_role("heading", name="Sign in", exact=True)
        ).to_be_visible(timeout=30000)

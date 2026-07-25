import re

from playwright.sync_api import Page, expect


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.signin_button = page.get_by_role("button", name=re.compile(r"Sign In", re.I)).first
        self.email_input = page.locator("input[type='email'], input[placeholder='Email'], input[name='email']").first
        self.password_input = page.locator("input[type='password'], input[placeholder='Password'], input[name='password']").first
        self.accessyouraccount_button = page.get_by_role("button", name=re.compile(r"Access Your Account", re.I)).first
        self.profile_button = page.locator(
            "button:has-text('Sneha injapuri'), "
            "button:has-text('Sneha'), "
            "button:has-text('My Account'), "
            "button[aria-haspopup='menu'], "
            "text=Sneha injapuri, text=Sneha"
        ).first

    def goto(self):
        self.page.goto("https://test.koseapp.com/signin")
        self.page.wait_for_load_state("domcontentloaded")

    def click_signin(self):
        if self.signin_button.count() > 0:
            expect(self.signin_button).to_be_visible(timeout=30000)
            self.signin_button.click()
            self.page.wait_for_load_state("domcontentloaded")

    def enter_email(self, email: str):
        expect(self.email_input).to_be_visible(timeout=30000)
        self.email_input.fill(email)

    def enter_password(self, password: str):
        expect(self.password_input).to_be_visible(timeout=30000)
        self.password_input.fill(password)

    def click_accessaccount(self):
        expect(self.accessyouraccount_button).to_be_visible(timeout=30000)
        expect(self.accessyouraccount_button).to_be_enabled(timeout=30000)
        self.accessyouraccount_button.click()

    def login(self, email: str, password: str):
        """Complete login flow: navigate to sign-in, enter credentials, submit, and wait for navigation."""
        if "/signin" not in self.page.url.lower():
            self.goto()

        if self.signin_button.count() > 0:
            self.click_signin()

        self.enter_email(email)
        self.enter_password(password)
        self.click_accessaccount()
        self.page.wait_for_load_state("networkidle")

    def assert_profile_name_visible(self):
        expect(self.profile_button).to_be_visible(timeout=60000)
        print("[LOGIN] Profile name/button visible after login")





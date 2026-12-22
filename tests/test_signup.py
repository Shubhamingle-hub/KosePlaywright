import re

import pytest
from playwright.sync_api import expect
from pages.koseapp_signup_page import SignupPage


def fill_valid_signup_fields(signup):
    signup.first_name_input.fill("Sample")
    signup.last_name_input.fill("Automation")
    signup.phone_input.fill("2025550100")
    signup.email_input.fill("qa.signup@example.invalid")
    signup.password_input.fill("Abc123!x")
    signup.confirm_password_input.fill("Abc123!x")


def test_signup_form_and_return_to_signin(page, base_url):
    """Scenario: A visitor can open sign-up and return to sign-in.

    Given the visitor opens the account creation page
    When the required fields are inspected and Sign In is selected
    Then the form starts unsubmitted and the sign-in page opens
    """
    signup = SignupPage(page, base_url)
    signup.goto()

    for field in (
        signup.first_name_input,
        signup.last_name_input,
        signup.phone_input,
        signup.email_input,
        signup.password_input,
        signup.confirm_password_input,
    ):
        expect(field).to_be_visible()
    expect(signup.create_account_button).to_be_disabled()

    signup.signin_link.click()
    expect(page).to_have_url(re.compile(r"/signin(?:[/?#]|$)"), timeout=30000)
    expect(page.get_by_role("heading", name="Welcome Back")).to_be_visible()


def test_signup_with_google_opens_google_signin(page, base_url):
    """Scenario: Google sign-up starts the external OAuth flow.

    Given the visitor is on the account creation page
    When Continue with Google is selected
    Then Google's sign-in page opens without entering credentials
    """
    signup = SignupPage(page, base_url)
    signup.goto()
    signup.start_google_signup()


def test_signup_rejects_malformed_email(page, base_url):
    """Scenario: A malformed email is rejected on the sign-up form.

    Given the visitor is on the account creation page
    When a value without valid email syntax is entered
    Then an email validation message appears and submission remains disabled
    """
    signup = SignupPage(page, base_url)
    signup.goto()
    signup.email_input.fill("not-an-email")

    expect(page.get_by_text("Please enter a valid email address", exact=True)).to_be_visible()
    expect(signup.create_account_button).to_be_disabled()


def test_signup_rejects_incomplete_phone(page, base_url):
    """Scenario: A phone number with fewer than ten digits is rejected.

    Given the visitor is on the account creation page
    When an incomplete phone number is entered
    Then a phone validation message appears
    """
    signup = SignupPage(page, base_url)
    signup.goto()
    signup.phone_input.fill("123")

    expect(
        page.get_by_text("Please enter a valid 10-digit phone number", exact=True)
    ).to_be_visible()


def test_signup_phone_input_limits_value_to_ten_digits(page, base_url):
    """Scenario: Extra phone digits are normalized to the supported length.

    Given the visitor is on the account creation page
    When an eleven-digit phone number is entered
    Then the input retains the formatted ten-digit value
    """
    signup = SignupPage(page, base_url)
    signup.goto()
    signup.phone_input.fill("20255501001")

    expect(signup.phone_input).to_have_value("(202) 555-0100")


@pytest.mark.parametrize(
    ("password", "error"),
    [
        ("short", "Password must be at least 8 characters long"),
        ("12345678", "Password must contain at least one lowercase letter"),
    ],
)
def test_signup_rejects_weak_password(page, base_url, password, error):
    """Scenario: Password length and character requirements are enforced.

    Given the visitor is on the account creation page
    When a too-short or character-incomplete password is entered
    Then the corresponding password validation message appears
    """
    signup = SignupPage(page, base_url)
    signup.goto()
    signup.password_input.fill(password)

    expect(page.get_by_text(error, exact=True)).to_be_visible()
    expect(signup.create_account_button).to_be_disabled()


def test_valid_signup_details_enable_submit_without_creating_account(page, base_url):
    """Scenario: Valid sign-up details enable submission without sending the form.

    Given the visitor enters syntactically valid details and required consents
    When the password fields match
    Then Create Account is enabled while optional account-update SMS consent stays off
    """
    signup = SignupPage(page, base_url)
    signup.goto()
    fill_valid_signup_fields(signup)
    signup.consent_to_verification_codes()
    signup.accept_terms()

    expect(signup.account_updates_checkbox).not_to_be_checked()
    expect(signup.create_account_button).to_be_enabled()


def test_signup_requires_terms_acceptance(page, base_url):
    """Scenario: The account cannot be submitted without accepting the terms.

    Given all sign-up fields are valid and verification-code consent is selected
    When the Terms of Service consent remains unchecked
    Then Create Account stays disabled
    """
    signup = SignupPage(page, base_url)
    signup.goto()
    fill_valid_signup_fields(signup)
    signup.consent_to_verification_codes()

    expect(signup.terms_checkbox).not_to_be_checked()
    expect(signup.create_account_button).to_be_disabled()


def test_signup_rejects_mismatched_passwords(page, base_url):
    """Scenario: Password confirmation must match the chosen password.

    Given the visitor is on the account creation page
    When different values are entered in the password fields
    Then a mismatch message appears and submission remains disabled
    """
    signup = SignupPage(page, base_url)
    signup.goto()
    signup.password_input.fill("SafeDummy!123")
    signup.confirm_password_input.fill("SafeDummy!124")

    expect(page.get_by_text("Passwords do not match", exact=True)).to_be_visible()
    expect(signup.create_account_button).to_be_disabled()

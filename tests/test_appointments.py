import re

import pytest
from playwright.sync_api import expect
from pages.koseapp_appointments_page import AppointmentsPage


def test_appointments_redirects_unauthenticated_user(page, base_url):
    """Scenario: A guest cannot open the appointments page.

    Given there is no authenticated browser session
    When the user opens the appointments URL directly
    Then the app redirects to sign-in and displays the sign-in heading
    """
    page.goto(
        f"{base_url.rstrip('/')}/profile/appointments",
        wait_until="domcontentloaded",
    )

    expect(page).to_have_url(re.compile(r"/signin(?:[/?#]|$)"), timeout=30000)
    expect(page.get_by_role("heading", name="Welcome Back")).to_be_visible(timeout=30000)


@pytest.mark.parametrize(
    "route",
    ["/profile/liked-listings", "/profile/disliked-listings"],
)
def test_saved_listing_pages_redirect_unauthenticated_user(page, base_url, route):
    """Scenario: Guests cannot open saved-list pages directly.

    Given there is no authenticated browser session
    When the user opens a liked- or disliked-listings URL
    Then the app redirects the guest to the sign-in page
    """
    page.goto(f"{base_url.rstrip('/')}{route}", wait_until="domcontentloaded")

    expect(page).to_have_url(re.compile(r"/signin(?:[/?#]|$)"), timeout=30000)
    expect(page.get_by_role("heading", name="Welcome Back")).to_be_visible(timeout=30000)


def test_verify_appointments_statuses(logged_in_page, base_url):
    """Scenario: Seeded appointments expose the expected statuses.

    Given the configured account has appointment records for every supported status
    When the authenticated user opens My Appointments
    Then at least one card is found for Pending, Missed, Cancelled, and Completed
    """
    page = logged_in_page
    appts = AppointmentsPage(page, base_url)
    appts.goto_appointments()
    results = appts.verify_statuses()
    for status, count in results.items():
        assert count > 0, f"Expected seeded appointment data for status {status}, found {count}"


def test_verify_appointment_types(logged_in_page, base_url):
    """Scenario: Appointment cards expose a recognized meeting type.

    Given the configured account has appointment records
    When the authenticated user opens My Appointments
    Then at least one card is identified as In-Person, Video, or Virtual
    """
    page = logged_in_page
    appts = AppointmentsPage(page, base_url)
    appts.goto_appointments()
    types = appts.verify_appointment_types()
    assert types["In-Person"] + types["Video"] + types["Virtual"] > 0, (
        f"Expected appointment cards with a recognized type, found {types}"
    )

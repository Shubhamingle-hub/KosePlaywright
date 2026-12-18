from pages.koseapp_appointments_page import AppointmentsPage


def test_verify_appointments_statuses(logged_in_page, base_url):
    page = logged_in_page
    appts = AppointmentsPage(page, base_url)
    appts.goto_appointments()
    results = appts.verify_statuses()
    for status, count in results.items():
        assert count > 0, f"Expected seeded appointment data for status {status}, found {count}"


def test_verify_appointment_types(logged_in_page, base_url):
    page = logged_in_page
    appts = AppointmentsPage(page, base_url)
    appts.goto_appointments()
    types = appts.verify_appointment_types()
    assert types["In-Person"] + types["Video"] + types["Virtual"] > 0, (
        f"Expected appointment cards with a recognized type, found {types}"
    )

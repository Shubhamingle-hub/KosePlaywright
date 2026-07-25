from pages.koseapp_appointments_page import AppointmentsPage


def test_verify_appointments_statuses(logged_in_page):
    page = logged_in_page
    appts = AppointmentsPage(page)

    print("[TEST] Navigating to Appointments")
    appts.goto_appointments()

    print("[TEST] Verifying appointment statuses (Pending/Missed/Cancelled/Completed)")
    results = appts.verify_statuses()
    print(f"[TEST] Appointment status summary: {results}")


def test_verify_appointment_types(logged_in_page):
    page = logged_in_page
    appts = AppointmentsPage(page)

    print("[TEST] Navigating to Appointments for type checks")
    appts.goto_appointments()

    print("[TEST] Verifying In-Person and Video/Virtual appointment types")
    types = appts.verify_appointment_types()
    print(f"[TEST] Appointment types summary: {types}")

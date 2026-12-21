import re
from playwright.sync_api import expect
from config import TEST_URL, EMAIL, PASSWORD


def test_appointments_quick(page):
    """Diagnostic flow for login and appointment navigation.

    Opens the configured site, signs in, and attempts to open My Appointments.
    It prints status counts from the page but currently does not assert those
    counts, so it is exploratory rather than a strict regression check.
    """
    page.set_viewport_size({"width": 1400, "height": 900})
    page.goto(TEST_URL)

    # 1) Open Sign In
    page.get_by_role("button", name="Sign In").click()

    # 2) Login
    page.get_by_placeholder("Email").fill(EMAIL)
    page.get_by_placeholder("Password").fill(PASSWORD)
    page.get_by_role(
        "button", name=re.compile(r"Access Your Account|Continue with Email", re.I)
    ).click()

    # 3) Verify login by checking main nav
    page.wait_for_load_state("networkidle")
    expect(page.get_by_role("link", name="Buy").first).to_be_visible(timeout=30000)

    # 4) Click profile button (user name shown)
    # Try a few simple selectors, use JS click fallback for reliability
    profile_btn = page.locator("button:has-text('My Account')").first
    if profile_btn.count() == 0:
        profile_btn = page.locator("button:has-text('Sneha')").first
    if profile_btn.count() == 0:
        profile_btn = page.locator("button[aria-haspopup='menu']").first
    if profile_btn.count() > 0:
        try:
            profile_btn.evaluate("el=>el.click()")
        except Exception:
            profile_btn.click()

    # 5) Click My Appointments in the menu
    appt = page.locator("a[href*='/profile/appointments'], a:has-text('My Appointments'), button:has-text('My Appointments')").first
    if appt.count() > 0:
        try:
            appt.evaluate("el=>el.click()")
        except Exception:
            appt.click()
    else:
        # fallback: navigate directly
        page.goto(TEST_URL.rstrip("/") + "/profile/appointments")

    # wait for appointments content
    try:
        page.wait_for_selector("text=My Appointments", timeout=15000)
    except Exception:
        page.wait_for_load_state("networkidle")

    # Count statuses by scanning visible text in main
    js = """
    (() => {
      const root = document.querySelector('main') || document.body;
      const text = (root && root.innerText) || '';
      return {
        pending: (text.match(/pending/ig)||[]).length,
        missed: (text.match(/missed/ig)||[]).length,
        cancelled: (text.match(/cancelled|canceled/ig)||[]).length,
        completed: (text.match(/completed/ig)||[]).length
      };
    })();
    """

    counts = page.evaluate(js)
    print(f"Appointment counts: {counts}")

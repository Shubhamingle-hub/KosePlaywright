import re
from playwright.sync_api import Page, expect


class AppointmentsPage:
    """Page object to interact with user appointments (pending/missed/cancelled/completed).

    This object prefers non-fatal checks: it logs counts for each status and
    returns booleans so tests can decide whether to assert. This avoids
    unexpected AssertionErrors when an environment has no appointments.
    """

    def __init__(self, page: Page, base_url: str = "https://dev.koseapp.com/"):
        self.page = page
        self.base_url = base_url

    def goto_appointments(self):
        # Short, reliable navigation: go directly to the profile appointments route
        self.page.goto(self.base_url + "profile/appointments")
        try:
            # Wait for the page heading to appear (client renders this)
            self.page.wait_for_selector("text=My Appointments", timeout=15000)
        except Exception:
            # best-effort: wait for network idle if heading not found
            try:
                self.page.wait_for_load_state("networkidle", timeout=15000)
            except Exception:
                pass
        return

        # Fallback: try the profile-scoped URL first (server route), then any link/button
        try:
            self.page.goto(self.base_url + "profile/appointments")
            self.page.wait_for_load_state("domcontentloaded")
            try:
                loading = self.page.locator("text=Loading appointments...")
                if loading.count() > 0:
                    loading.wait_for(state="detached", timeout=15000)
            except Exception:
                pass
            return
        except Exception:
            pass0

        try:
            self.page.goto(self.base_url + "appointments")
            self.page.wait_for_load_state("domcontentloaded")
            try:
                loading = self.page.locator("text=Loading appointments...")
                if loading.count() > 0:
                    loading.wait_for(state="detached", timeout=15000)
            except Exception:
                pass
            return
        except Exception:
            pass

        try:
            link = self.page.locator("a, button").filter(has_text=re.compile(r"appointments?", re.I)).first
            if link.count() > 0:
                link.click()
                self.page.wait_for_load_state("domcontentloaded")
                return
        except Exception:
            print("[APPTS] Could not navigate to appointments page via profile menu, link, or URL")

    def _count_by_status(self, status_text: str) -> int:
        # Prefer scoped search inside the main appointments area (less noise)
        try:
            main = self.page.locator('main').first
            if main.count() > 0:
                # look for tab-like elements inside main
                tab = main.locator("a, button, li, span").filter(has_text=re.compile(status_text, re.I)).first
                if tab.count() > 0:
                    txt = tab.text_content() or ""
                    m = re.search(r"(\d[\d,]*)", txt)
                    if m:
                        return int(m.group(1).replace(",", ""))

                # fallback: count any nodes inside main that contain the status text
                matches = main.locator(f"text=/{status_text}/i")
                cnt = matches.count()
                if cnt > 0:
                    return cnt
        except Exception:
            pass

        # Last-resort: broad page-wide search for status words
        try:
            matches = self.page.locator(f"text=/{status_text}/i")
            return matches.count()
        except Exception:
            return 0

    def verify_statuses(self):
        statuses = ["Pending", "Missed", "Cancelled", "Completed"]
        results = {}
        for s in statuses:
            cnt = self._count_by_status(s)
            results[s] = cnt
            if cnt > 0:
                print(f"[APPTS] {s} appointments found: {cnt}")
            else:
                print(f"[APPTS] {s} appointments: none found")

        # If all zero, try a JS evaluation fallback which can be more resilient
        if sum(results.values()) == 0:
            try:
                js_counts = self.page.evaluate("""
                    (() => {
                        const root = document.querySelector('main') || document;
                        const text = (root && root.innerText) || '';
                        return {
                            Pending: (text.match(/pending/ig) || []).length,
                            Missed: (text.match(/missed/ig) || []).length,
                            Cancelled: (text.match(/cancelled|canceled/ig) || []).length,
                            Completed: (text.match(/completed/ig) || []).length
                        };
                    })();
                """)
                if isinstance(js_counts, dict):
                    # merge and report
                    for k, v in js_counts.items():
                        results[k] = v
                        if v > 0:
                            print(f"[APPTS][JS] {k} appointments found: {v}")
                        else:
                            print(f"[APPTS][JS] {k} appointments: none found")
            except Exception:
                pass

        return results

    def verify_appointment_types(self):
        # Check for in-person and video chat mentions inside appointment cards
        types = {"In-Person": 0, "Video": 0, "Video Chat": 0, "Virtual": 0}
        try:
            cards = self.page.locator(".appointment-card, .appointment, .appts-list li, div.appt")
            total = cards.count()
            for i in range(total):
                text = cards.nth(i).text_content() or ""
                if re.search(r"in[- ]?person", text, re.I):
                    types["In-Person"] += 1
                if re.search(r"video|virtual|video chat", text, re.I):
                    types["Video Chat"] += 1

            print(f"[APPTS] In-Person appointments: {types['In-Person']}")
            print(f"[APPTS] Video/Virtual appointments: {types['Video Chat']}")
            return types
        except Exception as e:
            print(f"[APPTS] Error while scanning appointment types: {e}")
            return types

from pages.koseapp_footer_page import FooterPage

def test_footer(logged_in_page, base_url):
    """Scenario: Footer navigation is available from the home page.

    Given the user is signed in
    When the home page footer is inspected
    Then the footer helper verifies the expected navigation links
    """
    page = logged_in_page

    footer = FooterPage(page, base_url)
    footer.goto_home()
    footer.verify_footer_links()

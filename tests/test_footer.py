from pages.koseapp_footer_page import FooterPage

def test_footer(logged_in_page, base_url):
    page = logged_in_page

    footer = FooterPage(page, base_url)
    footer.goto_home()
    footer.verify_footer_links()

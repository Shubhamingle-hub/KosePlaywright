import os
import pytest
from playwright.sync_api import Page
from pages.koseapp_homeloans_page import HomeLoansPage


def test_home_loan(logged_in_page, base_url):
    """Scenario: An authenticated user opens the home-loan experience.

    Given the user is signed in
    When the home-loan page object explores the loan flow
    Then the page-object checks for that experience are performed
    """
    homeloans_page = HomeLoansPage(logged_in_page, base_url)


    # ✅ Step 1: Home Loans Method call
    homeloans_page.explore_home_loans()

import pytest
from playwright.sync_api import expect

from pages.koseapp_property_search_page import KoseappPropertySearchPage


def test_combined_filters_narrow_results_and_can_be_reset(page, base_url):
    """Scenario: Combined filters narrow listings and reset restores results.

    Given the Buy search page has property listings
    When Condos, two or more bedrooms, and two or more bathrooms are applied
    Then results narrow and resetting the filters restores the original count
    """
    search = KoseappPropertySearchPage(page, base_url)
    search.open_buy_search()
    initial_count = search.result_count()

    search.apply_condo_bed_bath_filters()
    expect(search.results_heading).not_to_contain_text(
        f"{initial_count:,} Homes", timeout=45000
    )
    filtered_count = search.result_count()
    assert filtered_count < initial_count
    expect(search.property_cards.first).to_be_visible()

    search.reset_filters()
    expect(search.results_heading).to_contain_text(
        f"{initial_count:,} Homes", timeout=45000
    )


@pytest.mark.parametrize(
    ("sort_label", "reverse"),
    [
        ("Price (Low to High)", False),
        ("Price (High to Low)", True),
    ],
)
def test_price_sort_orders_visible_non_boosted_listings(
    page, base_url, sort_label, reverse
):
    """Scenario: Price sorting orders regular visible listings.

    Given the Buy search page has regular listings
    When the selected price sort direction is applied
    Then non-boosted listing prices appear in the requested order
    """
    search = KoseappPropertySearchPage(page, base_url)
    search.open_buy_search()

    search.sort_by(sort_label)

    prices = search.visible_non_boosted_prices()
    expected = sorted(prices, reverse=reverse)
    assert prices == expected, (
        f"{sort_label} should order visible listing prices; got {prices}"
    )


def test_pagination_loads_a_different_results_page(page, base_url):
    """Scenario: Pagination opens the next set of property listings.

    Given the first page of Buy listings is displayed
    When the user selects Next page
    Then page 2 loads with a different first listing
    """
    search = KoseappPropertySearchPage(page, base_url)
    search.open_buy_search()

    first_page_listing, second_page_listing = search.go_to_page_two()

    assert first_page_listing
    assert second_page_listing
    assert second_page_listing != first_page_listing


def test_guest_save_search_requires_sign_in(page, base_url):
    """Scenario: Guests must sign in before saving a property search.

    Given a guest is viewing Buy listings
    When the guest selects Save Search
    Then the sign-in prompt appears instead of saving the search
    """
    search = KoseappPropertySearchPage(page, base_url)
    search.open_buy_search()

    search.request_save_search()

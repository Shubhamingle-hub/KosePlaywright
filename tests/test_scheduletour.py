from datetime import datetime

import pytest
from pages.koseapp_scheduletour_page import KoseappScheduleTourPage


def test_schedule_tour(logged_in_page, base_url):
    """Scenario: A signed-in user schedules a property tour.

    Given the user is signed in and a property has available tour slots
    When the user selects a Dallas property, date, time, and In-Person tour type
    Then the Schedule Tour form is submitted

    This test creates a tour request in the configured environment.
    """

    #home_page = HomePage(logged_in_page)

    # ✅ User already logged in → Go to Buy page
    #home_page.click_buy_button()

    # ✅ Create tour page instance
    tour_page = KoseappScheduleTourPage(logged_in_page, base_url)

    # ✅ Start scheduling flow
    tour_page.search_city("Dallas, TX")
    tour_page.open_first_property_card()
    tour_page.select_date_and_time(datetime.now().strftime("%a %d %b %Y"), "09:00 AM")
    tour_page.choose_tour_type("In-Person")
    tour_page.confirm_schedule()


@pytest.mark.parametrize(
    ("date", "time", "error"),
    [
        ("", "09:00 AM", "date must"),
        ("not-a-date", "09:00 AM", "date must"),
        ("Mon 20 Dec 2021", "09:00 AM", "past"),
    ],
)
def test_invalid_tour_date_is_rejected(page, base_url, date, time, error):
    """Scenario: A missing, malformed, or past tour date is rejected.

    Given the tour date/time selector is called with invalid date data
    When the page object validates the requested date
    Then it raises ValueError before interacting with the scheduling form
    """
    tour_page = KoseappScheduleTourPage(page, base_url)

    with pytest.raises(ValueError, match=error):
        tour_page.select_date_and_time(date, time)


def test_invalid_tour_time_is_rejected(page, base_url):
    """Scenario: A malformed tour time is rejected before the form is used.

    Given the current date and a time that is not valid 12-hour clock input
    When the page object validates the date/time request
    Then it raises ValueError without submitting a tour request
    """
    tour_page = KoseappScheduleTourPage(page, base_url)

    with pytest.raises(ValueError, match="time must"):
        tour_page.select_date_and_time(datetime.now().strftime("%a %d %b %Y"), "25:90 PM")


@pytest.mark.parametrize("tour_type", ["", "Drive-By", "Virtual"])
def test_unsupported_tour_type_is_rejected(page, base_url, tour_type):
    """Scenario: Unsupported tour types are rejected.

    Given a tour type not offered by the scheduling form
    When the page object validates the requested type
    Then it raises ValueError without selecting a type or submitting a tour
    """
    tour_page = KoseappScheduleTourPage(page, base_url)

    with pytest.raises(ValueError, match="Unsupported tour type"):
        tour_page.choose_tour_type(tour_type)

from datetime import datetime, timedelta

from langchain.tools import tool


from data_sdr_agent import (COURSES, COURSE_PRICE, COURSE_START_DATES,
                            UNAVAILABLE_VISIT_DATES, COURSE_PHOTOS)


@tool
def get_courses_list() -> list[dict]:
    """Return the list of available courses."""
    return COURSES


@tool
def get_course_photos(course_id: int) -> list[str]:
    """Return the list of photos for a given course"""
    return COURSE_PHOTOS.get(course_id, [])


@tool
def get_course_payment_options(course_id: int) -> dict:
    """Return the payment options and price details for a given course."""
    course_price = COURSE_PRICE.get(course_id, {})
    formated_prices = {}

    for key, value in course_price.items():
        if key.endswith("fee"):
            formated_prices[key] = f"R$ {value:.2f}"
        else:
            formated_prices[key] = value
    return formated_prices


@tool
def get_course_start_dates(course_id: int) -> list[str]:
    """Return the start dates for a given course."""
    dates = [date for date in COURSE_START_DATES.get(course_id, [])]
    return dates


@tool
def get_next_available_visit_dates() -> list[str]:
    """Return the next available dates for scheduling a visit."""
    today = datetime.now().date()
    available_dates = []
    for i in range(1, 31):  # Check the next 30 days
        potential_date = today + timedelta(days=i)
        if potential_date.strftime("%Y-%m-%d") not in UNAVAILABLE_VISIT_DATES:
            available_dates.append(potential_date.strftime("%Y-%m-%d (%a)"))
        if len(available_dates) >= 15:  # Limit to next 15 available dates
            break
    return available_dates


@tool
def schedule_visit(
        lead_name: str, interest_course: str, visit_date: datetime) -> str:
    """Schedule a visit for the lead to discuss the course."""
    course = next((c for c in COURSES if c["name"] == interest_course), None)
    if not course:
        return "Course not found."

    if visit_date.strftime("%Y-%m-%d") in UNAVAILABLE_VISIT_DATES:
        return "The selected date is unavailable for visits. \
Please choose another date."

    return (f"Visit scheduled for {lead_name} for enrollment in the course "
            f"'{course['name']}' on \
{visit_date.strftime('%Y-%m-%d %H:%M:%S')}.")

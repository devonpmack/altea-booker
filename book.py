import argparse
from datetime import datetime, timedelta

from playwright.sync_api import sync_playwright, Page

import config

EVENT_FILTERS = {
    "json": {
        "type": "value",
        "value": {
            "textSearch": config.SEARCH_TERM,
            "calendarGroupId": f"{config.COMMUNITY_ID}|||{config.CALENDAR_GROUP}",
            "tags": [],
            "onlyAvailable": False,
        },
    }
}


def build_schedule_url(date: str) -> str:
    return (
        f"{config.BASE_URL}/booking"
        f"?date={date}"
        f"&calendarGroup={config.CALENDAR_GROUP}"
        f"&communityId={config.COMMUNITY_ID}"
    )


def set_filters(page: Page) -> None:
    page.evaluate(
        "filters => localStorage.setItem('event_filters', JSON.stringify(filters))",
        EVENT_FILTERS,
    )


def login(page: Page) -> None:
    page.fill('input[placeholder="Enter your email..."]', config.EMAIL)
    page.fill('input[placeholder="Enter your password..."]', config.PASSWORD)
    page.click('button:has-text("Sign-In")')
    page.wait_for_url("**/booking**", timeout=15000)


def get_available_events(page: Page) -> list[dict]:
    page.wait_for_timeout(2000)
    links = page.query_selector_all('a[href*="/booking/evt_"]')
    events = []
    for link in links:
        text = link.inner_text()
        href = link.get_attribute("href")
        has_spots = "Book Now" in text
        events.append({
            "text": text.replace("\n", " | "),
            "href": href,
            "available": has_spots,
        })
    return events


def main():
    parser = argparse.ArgumentParser(description="Altea Pickleball Booker")
    parser.add_argument(
        "--date",
        help="Date to book in DD-MM-YYYY format (default: tomorrow)",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run browser in headless mode",
    )
    args = parser.parse_args()

    if args.date:
        date_str = args.date
    else:
        tomorrow = datetime.now() + timedelta(days=1)
        date_str = tomorrow.strftime("%d-%m-%Y")

    url = build_schedule_url(date_str)
    print(f"Booking date: {date_str}")
    print(f"Search: {config.SEARCH_TERM}")
    print(f"URL: {url}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=args.headless)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()

        print("\nNavigating to booking page...")
        page.goto(url)

        print("Setting filters...")
        set_filters(page)

        print("Logging in...")
        login(page)
        print("Logged in.")

        page.wait_for_load_state("networkidle")

        print(f"\nEvents for {date_str}:")
        print("-" * 60)

        events = get_available_events(page)
        if not events:
            print("  No events found.")
        for event in events:
            status = "AVAILABLE" if event["available"] else "FULL"
            print(f"  [{status}] {event['text']}")

        browser.close()


if __name__ == "__main__":
    main()

import argparse
from datetime import datetime, timedelta

from playwright.sync_api import sync_playwright, Page, Browser

import config


def build_schedule_url(date: str) -> str:
    return (
        f"{config.BASE_URL}/booking"
        f"?date={date}"
        f"&calendarGroup={config.CALENDAR_GROUP}"
        f"&communityId={config.COMMUNITY_ID}"
    )


def login(page: Page) -> None:
    page.fill('input[placeholder="Enter your email..."]', config.EMAIL)
    page.fill('input[placeholder="Enter your password..."]', config.PASSWORD)
    page.click('button:has-text("Sign-In")')
    page.wait_for_url("**/booking**", timeout=15000)


def get_available_courts(page: Page) -> list[dict]:
    page.wait_for_selector('a[href*="/booking/evt_"]', timeout=15000)

    links = page.query_selector_all('a[href*="/booking/evt_"]')
    courts = []
    for link in links:
        text = link.inner_text()
        href = link.get_attribute("href")
        has_spots = "Book Now" in text
        courts.append({
            "text": text.replace("\n", " | "),
            "href": href,
            "available": has_spots,
        })
    return courts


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
    print(f"URL: {url}")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=args.headless)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()

        print("Navigating to booking page...")
        page.goto(url)

        print("Logging in...")
        login(page)
        print("Logged in successfully.")

        print(f"\nAvailable courts for {date_str}:")
        print("-" * 60)

        courts = get_available_courts(page)
        for court in courts:
            status = "AVAILABLE" if court["available"] else "FULL"
            print(f"  [{status}] {court['text']}")

        browser.close()


if __name__ == "__main__":
    main()

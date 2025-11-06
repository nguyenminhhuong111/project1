"""Automation script to open Google Chrome and sign into Netflix.

This script uses Selenium WebDriver to automate Chrome. Provide Netflix
credentials either through environment variables, a .env file, or via
command-line arguments.
"""
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from typing import Optional

from selenium import webdriver
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


NETFLIX_LOGIN_URL = "https://www.netflix.com/login"
ENV_EMAIL = "NETFLIX_EMAIL"
ENV_PASSWORD = "NETFLIX_PASSWORD"


@dataclass
class Credentials:
    """Container for Netflix credentials."""

    email: str
    password: str


class NetflixLoginError(RuntimeError):
    """Raised when the login flow cannot complete successfully."""


def build_driver(headless: bool = False) -> webdriver.Chrome:
    """Create a Chrome WebDriver instance.

    Parameters
    ----------
    headless:
        Whether to run Chrome in headless mode. Headless mode makes the browser
        invisible but still performs the automation. When debugging, keep this
        flag False so you can observe the browser window.
    """

    options = Options()
    if headless:
        options.add_argument("--headless=new")
    options.add_argument("--start-maximized")
    options.add_argument("--disable-infobars")
    options.add_argument("--disable-extensions")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    return webdriver.Chrome(options=options)


def fetch_credentials(email: Optional[str], password: Optional[str]) -> Credentials:
    """Resolve credentials from CLI arguments or environment variables."""

    resolved_email = email or os.getenv(ENV_EMAIL)
    resolved_password = password or os.getenv(ENV_PASSWORD)

    if not resolved_email or not resolved_password:
        missing = []
        if not resolved_email:
            missing.append("email")
        if not resolved_password:
            missing.append("password")
        raise ValueError(
            "Missing credentials. Provide them via arguments or environment variables: "
            f"{', '.join(missing)}"
        )

    return Credentials(email=resolved_email, password=resolved_password)


def perform_login(driver: webdriver.Chrome, creds: Credentials, profile: Optional[str] = None) -> None:
    """Open Netflix in Chrome and perform the login sequence."""

    driver.get(NETFLIX_LOGIN_URL)
    wait = WebDriverWait(driver, 20)

    email_input = wait.until(EC.presence_of_element_located((By.ID, "id_userLoginId")))
    password_input = wait.until(EC.presence_of_element_located((By.ID, "id_password")))
    submit_button = wait.until(EC.element_to_be_clickable((By.CSS_SELECTOR, "button[data-uia='login-submit-button']")))

    email_input.clear()
    email_input.send_keys(creds.email)

    password_input.clear()
    password_input.send_keys(creds.password)

    submit_button.click()

    try:
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "[data-uia='profile-picker']")))
    except TimeoutException as exc:
        driver.save_screenshot("netflix_login_error.png")
        raise NetflixLoginError(
            "Login failed or took too long. A screenshot has been saved to netflix_login_error.png."
        ) from exc

    if profile:
        try:
            profile_element = wait.until(
                EC.element_to_be_clickable(
                    (By.XPATH, f"//span[contains(@class, 'profile-name') and normalize-space(text())='{profile}']")
                )
            )
            profile_element.click()
        except TimeoutException:
            print(
                f"Profile '{profile}' not found. Remaining on the profile selection screen.",
                file=sys.stderr,
            )


def parse_arguments(argv: list[str]) -> argparse.Namespace:
    """Parse command-line arguments."""

    parser = argparse.ArgumentParser(description="Log in to Netflix using Chrome via Selenium")
    parser.add_argument("--email", help="Netflix account email. Defaults to $NETFLIX_EMAIL if unset.")
    parser.add_argument(
        "--password",
        help="Netflix account password. Defaults to $NETFLIX_PASSWORD if unset.",
    )
    parser.add_argument(
        "--profile",
        help="Optional profile name to select after logging in (case-sensitive).",
    )
    parser.add_argument(
        "--headless",
        action="store_true",
        help="Run Chrome in headless mode (no visible browser window).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[list[str]] = None) -> int:
    args = parse_arguments(argv or sys.argv[1:])

    try:
        credentials = fetch_credentials(args.email, args.password)
    except ValueError as err:
        print(err, file=sys.stderr)
        return 1

    driver: Optional[webdriver.Chrome] = None
    try:
        driver = build_driver(headless=args.headless)
        perform_login(driver, credentials, profile=args.profile)
        print("Login successful. Close the browser window to end the session.")
        return 0
    except NetflixLoginError as err:
        print(err, file=sys.stderr)
        return 2
    finally:
        if driver and args.headless:
            driver.quit()


if __name__ == "__main__":
    raise SystemExit(main())

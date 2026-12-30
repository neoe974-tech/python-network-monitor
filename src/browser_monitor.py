"""A single-session Selenium browser availability check.

This optional companion performs one ordinary page load. It does not use
Tor, spoof browser identities, run parallel browsers, or bypass challenges.
"""
from __future__ import annotations

import argparse
import logging
import math
import time
from urllib.parse import urlparse

LOG = logging.getLogger("browser_monitor")


def validate_url(value: str, allow_external: bool = False) -> str:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("URL must be an absolute http:// or https:// address.")
    if parsed.username or parsed.password:
        raise ValueError("Credentials must not be embedded in the URL.")
    if parsed.hostname.lower() not in {"localhost", "127.0.0.1", "::1"} and not allow_external:
        raise ValueError(
            "External host blocked by default. Use --allow-external only "
            "when you own the host or have explicit permission."
        )
    return value


def positive_int(value: str) -> int:
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be a positive integer") from exc
    if number < 1:
        raise argparse.ArgumentTypeError("must be a positive integer")
    return number


def run_browser_check(url: str, timeout: int) -> int:
    # Selenium is optional, so the basic HTTP monitor works without it.
    try:
        from selenium import webdriver
    except ImportError:
        LOG.error("Selenium is not installed. Install the optional dependency with: pip install selenium")
        return 2

    options = webdriver.ChromeOptions()
    options.add_argument("--headless")
    driver = None
    started = time.perf_counter()
    try:
        # Selenium Manager handles the matching driver; no stealth or proxy setup.
        driver = webdriver.Chrome(options=options)
        driver.set_page_load_timeout(timeout)
        driver.get(url)
        elapsed_ms = (time.perf_counter() - started) * 1000
        ready_state = driver.execute_script("return document.readyState")
        title = driver.title
        print("Browser check")
        print("-------------")
        print(f"Page load completed: {ready_state == 'complete'}")
        print(f"Document title: {title!r}")
        print(f"Final URL: {driver.current_url}")
        print(f"Elapsed time: {elapsed_ms:.1f} ms")
        return 0 if ready_state == "complete" else 1
    except Exception as exc:
        elapsed_ms = (time.perf_counter() - started) * 1000
        LOG.error("Browser check failed (%s) after %.1f ms", type(exc).__name__, elapsed_ms)
        return 1
    finally:
        if driver is not None:
            driver.quit()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Load one page in a headless browser to check browser-level availability."
    )
    parser.add_argument("url", help="HTTP or HTTPS URL to check")
    parser.add_argument("--timeout", type=positive_int, default=15,
                        help="page-load timeout in seconds (default: 15)")
    parser.add_argument("--allow-external", action="store_true",
                        help="allow a non-localhost host; use only with authorization")
    return parser


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = build_parser().parse_args()
    try:
        url = validate_url(args.url, args.allow_external)
    except ValueError as exc:
        LOG.error("%s", exc)
        return 2
    return run_browser_check(url, args.timeout)


if __name__ == "__main__":
    raise SystemExit(main())

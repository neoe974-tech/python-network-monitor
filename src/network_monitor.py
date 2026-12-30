"""A small, rate-conscious HTTP availability monitor.

This tool is intended for localhost and systems the operator owns or is
explicitly authorized to monitor. External targets require --allow-external.
"""
from __future__ import annotations

import argparse
import asyncio
import logging
import math
import time
from dataclasses import dataclass
from urllib.parse import urlparse

import aiohttp

LOG = logging.getLogger("network_monitor")
MAX_REQUESTS = 25
MAX_CONCURRENCY = 3


@dataclass
class Result:
    number: int
    status: int | None
    elapsed_ms: float
    error: str | None = None


def validate_url(value: str, allow_external: bool = False) -> str:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("URL must be an absolute http:// or https:// address.")
    if parsed.username or parsed.password:
        raise ValueError("Credentials must not be embedded in the URL.")
    host = parsed.hostname.lower()
    local_hosts = {"localhost", "127.0.0.1", "::1"}
    if host not in local_hosts and not allow_external:
        raise ValueError(
            "External host blocked by default. Use --allow-external only "
            "when you own the host or have explicit permission."
        )
    return value


async def check_once(
    session: aiohttp.ClientSession, url: str, number: int
) -> Result:
    started = time.perf_counter()
    try:
        async with session.get(url, allow_redirects=False) as response:
            await response.read()
            elapsed = (time.perf_counter() - started) * 1000
            return Result(number, response.status, elapsed)
    except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
        elapsed = (time.perf_counter() - started) * 1000
        return Result(number, None, elapsed, type(exc).__name__)


async def monitor(
    url: str, requests: int, concurrency: int, interval: float, timeout: float
) -> list[Result]:
    connector = aiohttp.TCPConnector(limit=concurrency)
    client_timeout = aiohttp.ClientTimeout(total=timeout)
    headers = {"User-Agent": "PythonNetworkMonitor/1.0 (availability check)"}
    results: list[Result] = []
    semaphore = asyncio.Semaphore(concurrency)

    async with aiohttp.ClientSession(
        connector=connector, timeout=client_timeout, headers=headers
    ) as session:
        async def worker(number: int) -> Result:
            async with semaphore:
                if number > 1 and interval:
                    await asyncio.sleep(interval * (number - 1))
                return await check_once(session, url, number)

        tasks = [asyncio.create_task(worker(n)) for n in range(1, requests + 1)]
        results = await asyncio.gather(*tasks)

    return results


def print_report(results: list[Result], duration: float) -> None:
    successful = [r for r in results if r.status is not None and 200 <= r.status < 400]
    failed = [r for r in results if r not in successful]
    latencies = [r.elapsed_ms for r in results if r.status is not None]

    print("\nRequest results")
    print("---------------")
    for result in results:
        if result.status is not None:
            print(f"#{result.number:02d}  HTTP {result.status}  {result.elapsed_ms:.1f} ms")
        else:
            print(f"#{result.number:02d}  ERROR {result.error}  {result.elapsed_ms:.1f} ms")

    print("\nSummary")
    print("-------")
    print(f"Completed attempts: {len(results)}")
    print(f"Successful responses (HTTP 2xx/3xx): {len(successful)}")
    print(f"Other responses or errors: {len(failed)}")
    print(f"Elapsed time: {duration:.2f} seconds")
    if latencies:
        print(f"Average response time: {sum(latencies) / len(latencies):.1f} ms")
        print(f"Minimum response time: {min(latencies):.1f} ms")
        print(f"Maximum response time: {max(latencies):.1f} ms")
    if duration > 0:
        print(f"Observed completion rate: {len(results) / duration:.2f} attempts/second")


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def non_negative_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise argparse.ArgumentTypeError("must be a finite number greater than or equal to 0")
    return number


async def async_main(args: argparse.Namespace) -> int:
    try:
        url = validate_url(args.url, args.allow_external)
    except ValueError as exc:
        LOG.error("%s", exc)
        return 2

    if args.requests > MAX_REQUESTS:
        LOG.error("Request count cannot exceed %s.", MAX_REQUESTS)
        return 2
    if args.concurrency > MAX_CONCURRENCY:
        LOG.error("Concurrency cannot exceed %s.", MAX_CONCURRENCY)
        return 2

    started = time.perf_counter()
    results = await monitor(url, args.requests, args.concurrency, args.interval, args.timeout)
    print_report(results, time.perf_counter() - started)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Perform a small HTTP availability check against an authorized host."
    )
    parser.add_argument("url", help="HTTP or HTTPS URL to check")
    parser.add_argument("--requests", type=positive_int, default=5,
                        help=f"number of checks (1-{MAX_REQUESTS}; default: 5)")
    parser.add_argument("--concurrency", type=positive_int, default=1,
                        help=f"simultaneous checks (1-{MAX_CONCURRENCY}; default: 1)")
    parser.add_argument("--interval", type=non_negative_float, default=1.0,
                        help="seconds between scheduled checks (default: 1)")
    parser.add_argument("--timeout", type=positive_int, default=10,
                        help="per-request timeout in seconds (default: 10)")
    parser.add_argument("--allow-external", action="store_true",
                        help="allow a non-localhost host; use only with authorization")
    return parser


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    return asyncio.run(async_main(build_parser().parse_args()))


if __name__ == "__main__":
    raise SystemExit(main())

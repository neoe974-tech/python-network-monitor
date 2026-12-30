# Python Network Monitor

A small Python toolkit for learning HTTP availability monitoring, asynchronous
network checks, browser-level page loading, timeouts, and basic performance
reporting.

The repository provides two deliberately conservative tools:

- **HTTP monitor** — repeated, low-rate HTTP/HTTPS checks using aiohttp.
- **Browser monitor (optional)** — one headless Chrome/Chromium page load using
  Selenium, useful when you need to observe browser-level rendering/navigation.

Neither tool is a load generator. Both default to localhost-only operation.
External hosts require an explicit opt-in flag and must be owned by you or
covered by authorization.

## Features

- HTTP and HTTPS GET checks using aiohttp.
- Asynchronous request handling with asyncio.
- Configurable request count, concurrency, interval, and timeout.
- Accurate separation of HTTP responses from connection errors and timeouts.
- Summary containing response counts and latency measurements.
- Optional single-session Selenium page-load check.
- Localhost-only operation by default.
- No Tor integration, IP rotation, spoofed browser identities, parallel browser
  bursts, or challenge bypass.

## Requirements

- Python 3.10 or newer.
- pip.
- Network access to the local test server or authorized host.
- Optional browser check: Google Chrome or Chromium and the Selenium Python
  package. Selenium is not required for the HTTP monitor.

## Installation

Clone the repository:

    git clone https://github.com/neoe974-tech/python-network-monitor.git
    cd python-network-monitor

Create and activate a virtual environment:

Linux or macOS:

    python3 -m venv .venv
    source .venv/bin/activate

Windows PowerShell:

    py -m venv .venv
    .venv\Scripts\Activate.ps1

Install the HTTP monitor dependency:

    python -m pip install --upgrade pip
    pip install -r requirements.txt

To enable the optional browser monitor:

    pip install selenium

Install Chrome or Chromium separately if it is not already available. Selenium
Manager attempts to locate or obtain a compatible browser driver.

## Run locally

Start a local HTTP server in one terminal:

    python -m http.server 8000

In a second terminal, from the project directory and with the virtual
environment active, run the HTTP monitor:

    python src/network_monitor.py http://127.0.0.1:8000

The default is five checks, one at a time, with a one-second interval.

### Optional browser check

The browser monitor loads one page in one headless browser session:

    python src/browser_monitor.py http://127.0.0.1:8000

It reports the document title, final URL, whether the document reached the
complete ready state, and elapsed page-load time. It does not report raw HTTP
status codes because Selenium's browser navigation interface does not provide
that measurement directly.

## Command-line options

Show HTTP monitor options:

    python src/network_monitor.py --help

Example with a few checks against a host you own or are authorized to monitor:

    python src/network_monitor.py https://example.org --allow-external --requests 5 --concurrency 1 --interval 2 --timeout 10

Show browser monitor options:

    python src/browser_monitor.py --help

Example browser check for an authorized external host:

    python src/browser_monitor.py https://example.org --allow-external --timeout 15

The external-host flag is an explicit acknowledgement, not proof of permission.
Only use it for systems you own or have written authorization to test. Respect
the system owner's monitoring policy and stop if asked.

### HTTP monitor limits

| Option | Default | Maximum |
| --- | ---: | ---: |
| --requests | 5 | 25 |
| --concurrency | 1 | 3 |
| --interval | 1 second | No fixed maximum |
| --timeout | 10 seconds | No fixed maximum |

The browser monitor always performs one page load per invocation and does not
support concurrent browser sessions.

## Run tests

Install the base project dependencies, then run:

    python -m unittest discover -s tests -v

The browser monitor's validation tests do not require Selenium or a browser.

## Example output

    Request results
    ---------------
    #01  HTTP 200  4.8 ms
    #02  HTTP 200  3.9 ms

    Summary
    -------
    Completed attempts: 2
    Successful responses (HTTP 2xx/3xx): 2
    Other responses or errors: 0

Values above are illustrative; actual results depend on the machine and server.

## Project structure

    python-network-monitor/
    ├── README.md
    ├── requirements.txt
    ├── src/
    │   ├── __init__.py
    │   ├── network_monitor.py
    │   └── browser_monitor.py
    ├── tests/
    │   ├── test_monitor.py
    │   └── test_browser_monitor.py
    └── docs/
        ├── networking-basics.md
        └── browser-monitoring.md

## How the HTTP monitor works

1. The command-line parser reads the URL and monitoring options.
2. URL validation blocks non-localhost destinations unless explicitly allowed.
3. aiohttp creates an HTTP client session with a timeout and connection limit.
4. asyncio schedules a bounded set of checks.
5. Each check records the HTTP status and elapsed time, or the error type.
6. The report summarizes successful responses, errors, and latency.

A response with HTTP 404 or 500 is still a received HTTP response, but it is
not counted as a successful 2xx/3xx result. A timeout is an error, never a
successful response.

## Responsible use

Use this project for learning and for monitoring localhost or systems for which
you have explicit permission. Do not use it to disrupt services, evade rate
limits, bypass access controls, or generate excessive traffic. This project is
not designed for DDoS, stress testing, or capacity testing.

## License

See the LICENSE file.

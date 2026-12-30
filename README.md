# Python Network Monitor

A small Python command-line tool for checking HTTP availability and observing
response times. It demonstrates asynchronous Python, HTTP requests, timeouts,
basic error handling, and simple performance reporting.

This is an availability monitor, not a load-testing or stress-testing tool.
It deliberately has conservative limits: at most 25 checks per run and at most
3 simultaneous requests. External hosts are blocked unless the operator
explicitly supplies an opt-in flag.

## Features

- HTTP and HTTPS GET checks using aiohttp.
- Asynchronous request handling with asyncio.
- Configurable request count, concurrency, interval, and timeout.
- Accurate separation of HTTP responses from connection errors and timeouts.
- Summary containing response counts and latency measurements.
- Localhost-only operation by default.
- No Tor integration, IP rotation, spoofed browser identities, or flooding mode.

## Requirements

- Python 3.10 or newer.
- pip.
- Network access to the local test server or authorized host.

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

Install dependencies:

    python -m pip install --upgrade pip
    pip install -r requirements.txt

## Run locally

Start a local HTTP server in one terminal:

    python -m http.server 8000

In a second terminal, from the project directory and with the virtual
environment active, run:

    python src/network_monitor.py http://127.0.0.1:8000

The default is five checks, one at a time, with a one-second interval.

## Command-line options

    python src/network_monitor.py --help

Example with a few checks against a host you own or are authorized to monitor:

    python src/network_monitor.py https://example.org --allow-external --requests 5 --concurrency 1 --interval 2 --timeout 10

The external-host flag is an explicit acknowledgement, not proof of permission.
Only use it for systems you own or have written authorization to test. Respect
the system owner's monitoring policy and stop if asked.

Limits enforced by the program:

| Option | Default | Maximum |
| --- | ---: | ---: |
| --requests | 5 | 25 |
| --concurrency | 1 | 3 |
| --interval | 1 second | No fixed maximum |
| --timeout | 10 seconds | No fixed maximum |

## Run tests

Install the project dependencies, then run:

    python -m unittest discover -s tests -v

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
    │   └── network_monitor.py
    ├── tests/
    │   └── test_monitor.py
    └── docs/
        └── networking-basics.md

## How it works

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

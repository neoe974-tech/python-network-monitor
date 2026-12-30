# Optional browser availability check

The repository includes `src/browser_monitor.py` as an optional companion to
`src/network_monitor.py`. It uses Selenium and a locally installed Chrome or
Chromium browser to load one page and report whether the browser reached the
document's complete ready state.

## Install the optional dependency

Activate the project's virtual environment, then run:

    pip install selenium

Install Chrome or Chromium separately if it is not already available.
Selenium Manager attempts to locate or obtain a compatible driver.

## Run against localhost

Start a local server:

    python -m http.server 8000

Then run:

    python src/browser_monitor.py http://127.0.0.1:8000

For an external site, explicitly opt in and use only a host you own or are
authorized to monitor:

    python src/browser_monitor.py https://example.org --allow-external

## Scope and limitations

- One browser session and one page load per invocation.
- Headless browser mode; no parallel browser bursts.
- No Tor or other proxy configuration.
- No user-agent spoofing, stealth options, CAPTCHA handling, or challenge bypass.
- Selenium reports browser navigation and document state; this script does not
  claim to measure the server's raw HTTP status code.
- The base HTTP monitor does not require Selenium and remains the lightweight
  option for repeated, low-rate availability checks.

Always follow the monitored service's rules and obtain permission before
checking an external host.

# Networking basics

This document introduces the networking concepts used by Python Network Monitor.

## HTTP request and response

HTTP is an application-layer protocol used by clients and servers. The HTTP
monitor sends GET requests, which are commonly used to retrieve a resource.
A server replies with a status code and may return a response body.

Common status-code groups:

- 2xx: the request was handled successfully.
- 3xx: the client may need to follow a redirect.
- 4xx: the request has a client-side problem or is not permitted.
- 5xx: the server encountered an error.

The HTTP monitor does not follow redirects. It records the status code returned
by the URL supplied by the operator.

## Latency and timeout

Latency is the time between starting a request and receiving its response.
The HTTP monitor reports elapsed time in milliseconds.

A timeout means the request did not finish within the configured time limit.
It is recorded as an error, not as a successful response.

## Asynchronous programming

The async and await keywords let Python suspend a task while it waits for
network I/O. Other scheduled tasks can make progress during that wait.

asyncio.create_task schedules work, asyncio.gather collects task results,
and asyncio.Semaphore limits how many tasks may enter a protected section
at the same time.

## Connection limits

A connection pool reuses and limits network connections. The HTTP monitor
applies a small configured connector limit and also uses a semaphore. These
controls help keep the monitor's footprint modest.

## Browser-level checks

The optional browser monitor uses Selenium to load one page in a headless
Chrome or Chromium session. This observes browser navigation and the document
ready state, which is different from measuring only an HTTP response.

Selenium's browser navigation interface does not directly provide the raw
HTTP response status in this project. The browser monitor therefore reports
page-load completion, document title, final URL, and elapsed time instead.

## Localhost and proxies

127.0.0.1 and localhost refer to the local computer. Both tools permit only
these local destinations by default. The project does not configure a proxy
or Tor.

## Responsible monitoring

Monitoring can create load and may trigger security controls. Keep checks
infrequent, use only systems you own or are authorized to monitor, and follow
the service owner's rules. These programs are intentionally not load generators.

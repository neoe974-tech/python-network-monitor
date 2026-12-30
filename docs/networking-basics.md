# Networking basics

This document introduces the networking concepts used by Python Network Monitor.

## HTTP request and response

HTTP is an application-layer protocol used by clients and servers. This
project sends GET requests, which are commonly used to retrieve a resource.
A server replies with a status code and may return a response body.

Common status-code groups:

- 2xx: the request was handled successfully.
- 3xx: the client may need to follow a redirect.
- 4xx: the request has a client-side problem or is not permitted.
- 5xx: the server encountered an error.

The monitor does not follow redirects. It records the status code returned by
the URL supplied by the operator.

## Latency and timeout

Latency is the time between starting a request and receiving its response.
This program reports elapsed time in milliseconds.

A timeout means the request did not finish within the configured time limit.
It is recorded as an error, not as a successful response.

## Asynchronous programming

The async and await keywords let Python suspend a task while it waits for
network I/O. Other scheduled tasks can make progress during that wait.

asyncio.create_task schedules work, asyncio.gather collects task results,
and asyncio.Semaphore limits how many tasks may enter a protected section
at the same time.

## Connection limits

A connection pool reuses and limits network connections. This project applies
a small configured connector limit and also uses a semaphore. These controls
help keep the monitor's footprint modest.

## Localhost and proxies

127.0.0.1 and localhost refer to the local computer. The default mode permits
only these local destinations. The project does not configure a proxy or Tor.

## Responsible monitoring

Monitoring can create load and may trigger security controls. Keep checks
infrequent, use only systems you own or are authorized to monitor, and follow
the service owner's rules. This program is intentionally not a load generator.

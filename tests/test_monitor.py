import unittest

from src.network_monitor import (
    MAX_CONCURRENCY,
    MAX_REQUESTS,
    build_parser,
    non_negative_float,
    positive_int,
    validate_url,
)


class ValidationTests(unittest.TestCase):
    def test_accepts_local_http_url(self):
        self.assertEqual(
            validate_url("http://127.0.0.1:8000"),
            "http://127.0.0.1:8000",
        )

    def test_rejects_external_host_by_default(self):
        with self.assertRaises(ValueError):
            validate_url("https://example.org")

    def test_allows_external_host_only_with_explicit_opt_in(self):
        self.assertEqual(
            validate_url("https://example.org", allow_external=True),
            "https://example.org",
        )

    def test_rejects_non_http_scheme(self):
        with self.assertRaises(ValueError):
            validate_url("ftp://127.0.0.1/file")

    def test_rejects_credentials_in_url(self):
        with self.assertRaises(ValueError):
            validate_url("http://user:password@127.0.0.1:8000")

    def test_positive_integer(self):
        self.assertEqual(positive_int("3"), 3)
        with self.assertRaises(Exception):
            positive_int("0")

    def test_non_negative_interval(self):
        self.assertEqual(non_negative_float("0"), 0.0)
        with self.assertRaises(Exception):
            non_negative_float("-1")

    def test_parser_defaults(self):
        args = build_parser().parse_args(["http://localhost:8000"])
        self.assertEqual(args.requests, 5)
        self.assertEqual(args.concurrency, 1)
        self.assertEqual(args.interval, 1.0)
        self.assertEqual(args.timeout, 10)

    def test_safety_limits_are_conservative(self):
        self.assertEqual(MAX_REQUESTS, 25)
        self.assertEqual(MAX_CONCURRENCY, 3)


if __name__ == "__main__":
    unittest.main()

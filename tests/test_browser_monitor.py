import unittest

from src.browser_monitor import build_parser, positive_int, validate_url


class BrowserMonitorValidationTests(unittest.TestCase):
    def test_accepts_local_http_url(self):
        self.assertEqual(validate_url("http://localhost:8000"), "http://localhost:8000")

    def test_blocks_external_host_by_default(self):
        with self.assertRaises(ValueError):
            validate_url("https://example.org")

    def test_allows_external_with_explicit_opt_in(self):
        self.assertEqual(
            validate_url("https://example.org", allow_external=True),
            "https://example.org",
        )

    def test_rejects_invalid_scheme(self):
        with self.assertRaises(ValueError):
            validate_url("ftp://localhost/file")

    def test_rejects_url_credentials(self):
        with self.assertRaises(ValueError):
            validate_url("http://user:pass@localhost")

    def test_timeout_must_be_positive(self):
        self.assertEqual(positive_int("15"), 15)
        with self.assertRaises(Exception):
            positive_int("0")

    def test_parser_defaults(self):
        args = build_parser().parse_args(["http://localhost:8000"])
        self.assertEqual(args.timeout, 15)
        self.assertFalse(args.allow_external)


if __name__ == "__main__":
    unittest.main()

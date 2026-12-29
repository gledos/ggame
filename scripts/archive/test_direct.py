# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18"]
# ///
"""优先直连、不行才走代理。离线运行：uv run scripts/archive/test_direct.py"""
import unittest
import urllib.error
import urllib.request
from unittest.mock import MagicMock, patch

import download


class DirectFirst(unittest.TestCase):
    def open(self, direct, retry=True, proxies=None):
        opener = MagicMock()
        opener.open.side_effect = [direct]
        request = urllib.request.Request("https://example.org/a", data=b"x", headers={"Authorization": "k"})
        with (patch.object(urllib.request, "build_opener", return_value=opener), patch.object(urllib.request, "urlopen", return_value="代理") as self.proxy,
              patch.object(urllib.request, "getproxies", return_value={"https": "http://127.0.0.1:1"} if proxies is None else proxies),
              patch.object(urllib.request, "proxy_bypass", return_value=False), patch.object(download, "PROXY_HOSTS", set()) as self.hosts):
            try:
                return download.open_direct_first(request, 60, retry)
            finally:
                self.sent = opener.open.call_args.args[0]

    def test_direct_comes_first(self):
        self.assertEqual(self.open("直连"), "直连")
        self.proxy.assert_not_called()
        self.assertEqual((self.sent.data, self.sent.get_header("Authorization"), self.sent.get_method()), (b"x", "k", "POST"))

    def test_falls_back_and_remembers(self):
        self.assertEqual(self.open(urllib.error.URLError("断开")), "代理")
        self.assertEqual(self.hosts, {"example.org"})

    def test_answers_from_the_site_are_final(self):
        with self.assertRaises(urllib.error.HTTPError):
            self.open(urllib.error.HTTPError("u", 404, "", None, None))
        self.proxy.assert_not_called()

    def test_submissions_are_not_sent_twice_after_a_timeout(self):
        with self.assertRaises(TimeoutError):
            self.open(TimeoutError(), retry=False)
        self.proxy.assert_not_called()

    def test_no_proxy_configured(self):
        self.assertEqual(self.open("直连", proxies={}), "直连")


if __name__ == "__main__":
    unittest.main()

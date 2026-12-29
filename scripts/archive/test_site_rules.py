# /// script
# requires-python = ">=3.12"
# dependencies = ["ruamel.yaml>=0.18"]
# ///
"""各网站的网址规则。离线运行：uv run scripts/archive/test_site_rules.py"""
import unittest

import site_rules

NOTE = "6b2fed8c000000001600be6c"


class SiteRules(unittest.TestCase):
    def test_xiaohongshu_token_is_never_published(self):
        for site in ("xiaohongshu", "rednote"):
            clean = f"https://www.{site}.com/explore/{NOTE}"
            for host in (f"www.{site}.com", f"{site}.com"):
                for path in ("explore", "discovery/item"):
                    url = f"https://{host}/{path}/{NOTE}?xsec_token=AB=&xsec_source=pc_feed"
                    self.assertEqual((site_rules.cited_url(url), site_rules.public_url(url)), (clean, clean), url)
                    self.assertEqual(site_rules.metadata(url, "")["date"], "2026-12-27")
        url = f"https://www.xiaohongshu.com/user/profile/1/{NOTE}?a=1&xsec_token=T"
        self.assertEqual(site_rules.cited_url(url), f"https://www.xiaohongshu.com/user/profile/1/{NOTE}?a=1")

    def test_xiaohongshu_needs_the_full_link(self):
        url = f"https://www.xiaohongshu.com/explore/{NOTE}"
        self.assertIn("xsec_token", site_rules.problem(url))
        self.assertEqual(site_rules.problem(url + "?xsec_token=T"), "")
        self.assertIsNone(site_rules.find(url).login)

    def test_names_do_not_match_lookalike_domains(self):
        for url, name in (("https://m.weibo.cn/detail/1", "微博"), ("https://notweibo.com/a", ""), ("https://twitter.com/a/status/1", "Twitter"),
                          ("https://mp.weixin.qq.com/s/a", "微信"), ("https://tieba.baidu.com/p/1", "百度贴吧"), ("https://www.baidu.com/", ""),
                          ("https://www.greatfire.org/", ""), ("https://example.org/", "")):
            self.assertEqual(site_rules.site_name(url), name, url)

    def test_only_matching_pages_use_the_special_parser(self):
        for url, module in (("https://x.com/a/status/1", "x"), ("https://www.bilibili.com/read/cv1", "bilibili"), ("https://www.bilibili.com/video/BV1", ""),
                            ("https://bbs.nga.cn/read.php?tid=1", "nga"), ("https://www.facebook.com/a/posts/1", "facebook"),
                            ("https://www.facebook.com/a/videos/1", ""), ("https://www.coolapk.com/apk/1", ""), ("https://example.org/", "")):
            found = site_rules.poster(url)
            self.assertEqual(found.__module__ if found else "", module and f"site_rules.{module}", url)

    def test_domains_are_registered_once(self):
        domains = [domain for site in site_rules.SITES for domain in site.domains]
        self.assertEqual(len(domains), len(set(domains)))


if __name__ == "__main__":
    unittest.main()

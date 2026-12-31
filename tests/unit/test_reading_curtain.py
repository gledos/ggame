"""阅读黑幕的占位排版、加密和输入校验。"""
import base64
import hashlib
import json
import re
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from sitebuild import reading_curtain as curtain
from sitebuild.site import BuildError, Page


class CurtainTest(unittest.TestCase):
    def test_roundtrip(self):
        toc = '<nav class="md-nav md-nav--secondary"><a href="#章节">章节</a></nav>'
        body = ('<h2 id="章节">章节</h2><p>你好，世界。<!--备注--></p>'
                '<a href="https://example.org/" data-title="图注"><img width="123" height="45" src="photo.jpg"></a>'
                '<a class="footnote-ref" href="#fn:123">7</a>')
        html = toc * 2 + '<section data-sealed=""></section>' + curtain.START + body + curtain.END
        password = "本地测试口令"
        result = curtain.seal(html, password)
        for text in ("章节", "你好", "备注", "图注", "example.org", "photo.jpg", password):
            self.assertNotIn(text, result)
        for text in ('width="123"', 'height="45"', 'class="footnote-ref">7', "口口，口口。"):
            self.assertIn(text, result)
        data = base64.b64decode(re.search('data-sealed="([^"]+)"', result)[1])
        key = hashlib.pbkdf2_hmac("sha256", password.encode(), data[:16], curtain.ROUNDS, 32)
        plain = AESGCM(key).decrypt(data[16:28], data[28:], None)
        self.assertEqual(json.loads(plain), {"body": body, "toc": [toc, toc]})

    def test_toc_structure(self):
        nav = '<nav aria-label="目录" class="extra md-nav--secondary md-nav"><a>小节</a></nav>'
        other = '<nav><ul data-md-component="toc"><li>小节</li></ul></nav>'
        before, toc = curtain.extract_toc(f"<nav>主导航{nav}</nav>\n{other}")
        self.assertEqual(toc, [nav, other])
        self.assertNotIn("小节", before)
        self.assertIn("主导航", before)
        with self.assertRaises(BuildError):
            curtain.extract_toc('<ul data-md-component="toc"></ul>')

    def test_page_settings(self):
        with TemporaryDirectory() as folder, patch("sitebuild.site.DOCS", Path(folder)):
            source = Path(folder) / "示例.md"
            for fields, blocked, password in [
                ('reading_password: "0123"', True, "0123"),
                ('reading_password: "0123"\nreading_notice: "公开提示"', True, "0123"),
                ('no_crawl: true', True, None),
                ('title: 普通条目', False, None),
            ]:
                source.write_text(f"---\n{fields}\n---\n", encoding="utf-8")
                page = Page("示例.html", "<html></html>")
                self.assertEqual((page.no_crawl, page.reading_password), (blocked, password))
            source.write_text("---\nreading_password: 123\n---\n", encoding="utf-8")
            with self.assertRaises(BuildError):
                Page("示例.html", "")

    def test_invalid_reading_notice(self):
        with TemporaryDirectory() as folder, patch("sitebuild.site.DOCS", Path(folder)):
            source = Path(folder) / "示例.md"
            source.write_text("---\nreading_notice: 公开提示\n---\n", encoding="utf-8")
            with self.assertRaisesRegex(BuildError, "reading_notice.*reading_password"):
                Page("示例.html", "")
            for value in ("", '""', '"   "', "123", "false", "[提示]"):
                with self.subTest(value=value):
                    fields = f'reading_password: "0123"\nreading_notice: {value}'
                    source.write_text(f"---\n{fields}\n---\n", encoding="utf-8")
                    with self.assertRaisesRegex(BuildError, "reading_notice.*非空字符串"):
                        Page("示例.html", "")

    def test_missing_marker_stops_build(self):
        with self.assertRaises(BuildError):
            curtain.seal("<div>正文</div>", "test")

# /// script
# requires-python = ">=3.12"
# dependencies = ["trafilatura>=2.0", "ruamel.yaml>=0.18"]
# ///
"""漏图检查的测试，不联网：uv run scripts/archive/test_images.py"""

import unittest
import urllib.error
from unittest.mock import patch

import images
import internet_archive

SVG = "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='654' height='292'></svg>"
TEXT = "这是一段正文，讲的是一件事情的经过，写得足够长，好让识别库认出它是正文。" * 6


def page(*tags: str) -> bytes:
    return f"<html><body><article><h1>题</h1><p>{TEXT}</p>{''.join(f'<p>{tag}</p><p>{TEXT}</p>' for tag in tags)}</article></body></html>".encode()


class Images(unittest.TestCase):
    def test_placeholders_are_counted(self):
        for tag, count in (
            (f'<img src="{SVG}" style="width:654px;height:292px">', 1),
            (f'<img src="{SVG}" data-rawwidth="750" data-rawheight="1334">', 1),
            (f'<img src="{SVG}" style="width:24px;height:24px">', 0),  # 小图标
            (f'<img src="{SVG}" style="width:654px;height:292px;background-image:var(--sf-img-3)">', 0),
            ('<img src="data:image/webp;base64,' + "A" * 900 + '" width="654" height="292">', 0),
            ('<img src="/co9ne/a.webp" style="width:654px;height:292px">', 0),
        ):
            self.assertEqual(images.missing_in(page(tag)), count, tag[:90])

    def test_real_addresses_of_lazy_images(self):
        body = page('<img src="blank.gif" data-src="//cdn.org/a?fmt=png">', '<img src="/b.jpg">', '<img src="data:image/gif;base64,R0">')
        self.assertEqual(images.in_article(body, "https://a.org/x"), ["https://cdn.org/a?fmt=png", "https://a.org/b.jpg"])

    def test_only_a_plain_404_is_lost(self):
        body = page('<img src="/a.jpg">', '<img src="/b.jpg">', '<img src="/c.jpg">')
        def answer(url, **_):
            code = {"a": 404, "b": 503}.get(url[-5])
            if code:
                raise urllib.error.HTTPError(url, code, "", None, None)
            return b"x", "image/jpeg"
        with patch.object(internet_archive, "fetch", side_effect=answer), patch.object(internet_archive.time, "sleep"):
            self.assertEqual(internet_archive.lost_images("https://web.archive.org/web/20200101000000/https://a.org/x", body), (1, 2))

    def test_every_image_is_checked_when_images_were_used(self):
        body = page(*(f'<img src="/{name}.jpg">' for name in "abcdefg"))  # 缺的 b 不在抽查的第一、中间、最后三张里
        def answer(url, **_):
            if url.endswith("/b.jpg"):
                raise urllib.error.HTTPError(url, 404, "", None, None)
            return b"x", "image/jpeg"
        with patch.object(internet_archive, "fetch", side_effect=answer):
            for every, found in ((False, (0, 3)), (True, (1, 7))):
                self.assertEqual(internet_archive.lost_images("https://web.archive.org/web/20200101000000/https://a.org/x", body, every=every), found)


if __name__ == "__main__":
    unittest.main()

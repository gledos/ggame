"""横幅分享图：标题断行、缓存、信息框首图和封面样式。不联网。"""
from contextlib import redirect_stderr
from io import BytesIO, StringIO
from pathlib import Path
from ssl import SSLEOFError
from tempfile import TemporaryDirectory
import tomllib
import unittest
from unittest.mock import patch

from PIL import Image

from banner_assets import resolve_banner, versioned
from sitebuild import media, social_cards
from sitebuild.infobox_banner import background, lettering
from sitebuild.site import DOCS, ROOT, main_checkout
from sitebuild.social_cards import fit_title, font, render
from wiki_content import read_meta

ROOM, SIZES = 552, range(124, 47, -2)


class ReadBytesTests(unittest.TestCase):
    def test_dropped_connection_is_tried_again(self):
        with patch.object(media.time, "sleep"), redirect_stderr(StringIO()), patch.object(media, "HTTPSConnection") as connect:
            good = connect.return_value.getresponse.return_value
            good.status, good.read.return_value = 200, b"ok"
            connect.return_value.request.side_effect = [SSLEOFError(), None]
            self.assertEqual(media.read_bytes("https://media.gledos.science/a.jxl"), b"ok")
            connect.return_value.request.side_effect = SSLEOFError()
            connect.reset_mock()
            with self.assertRaises(SSLEOFError):
                media.read_bytes("https://media.gledos.science/a.jxl")
            self.assertEqual(connect.call_count, media.TRIES)
            connect.return_value.request.side_effect, good.status = None, 404
            connect.reset_mock()
            with self.assertRaises(ValueError):  # 图片不存在，重试也没用
                media.read_bytes("https://media.gledos.science/a.jxl")
            self.assertEqual(connect.call_count, 1)


class SocialCardTests(unittest.TestCase):
    def test_titles(self):
        for title, rows, clipped in [
            ("Blue Archive", 1, False),
            ("蔚蓝档案国际版差异", 2, False),
            ("斯科特·约翰·莫里森", 2, False),
            ("献给你的\n进行曲", 2, False),
            ("标题" * 40, 2, True),
            ("W" * 100, 2, True),
        ]:
            with self.subTest(title=title):
                face, lines = fit_title(title, ROOM, SIZES)
                self.assertEqual(len(lines), rows)
                self.assertEqual(lines[-1].endswith("…"), clipped)
                self.assertTrue(all(face.getlength(line) <= ROOM for line in lines))
                if not clipped:
                    self.assertEqual("".join(lines).replace(" ", ""), "".join(title.split()))
        self.assertTrue(fit_title("斯科特·约翰·莫里森", ROOM, SIZES)[1][0].endswith("·"))

    def test_worktrees_share_the_cache(self):
        with TemporaryDirectory() as folder:
            main, tree, module = (Path(folder).resolve() / name for name in ("main", "main/.claude/worktrees/a", "main/module"))
            (main / ".git/worktrees/a").mkdir(parents=True)
            for path, link in ((tree, f"gitdir: {main}/.git/worktrees/a\n"), (module, "gitdir: ../.git/modules/module\n")):
                path.mkdir(parents=True)
                (path / ".git").write_text(link)
            self.assertEqual([main_checkout(path) for path in (main, tree, module)], [main, main, module])

    def test_cache(self):
        with TemporaryDirectory() as folder, patch.object(social_cards, "CACHE", Path(folder)), \
                patch.object(social_cards, "read_media", lambda name: Image.new("RGBA", (300, 100), "red")):
            config = dict(title="Blue Archive", site="游戏和谐 Wiki", url="https://ggame.gledos.science/",
                          banner={"scene": "birch"})
            first, fresh = social_cards.card(config)
            self.assertTrue(fresh)
            config["banner"]["aliases"] = ["GH"]
            self.assertEqual(social_cards.card(config), (first, False))
            self.assertEqual(social_cards.card(config | {"title": "新标题"}), (first, False))
            for change in [dict(site="新站名"), dict(banner={"scene": "birch", "width": 30})]:
                updated, fresh = social_cards.card(config | change)
                self.assertTrue(fresh)
                self.assertNotEqual(updated.name, first.name)
                self.assertEqual(social_cards.card(config | change), (updated, False))

    def test_infobox(self):
        with TemporaryDirectory() as folder, patch.object(social_cards, "CACHE", Path(folder)):
            page = Path(folder) / "entry.md"
            photo = "https://media.gledos.science/ggame/people/test/photo.jxl"
            page.write_text(f"> [!summary inline end]+ 人物\n>\n> ![照片]({photo}){{ width=240 }}\n"
                            f"> ![封面]({photo}.png)\n")
            settings = {"infobox": True, "subtitle": "Kenshi Yonezu"}
            banner = resolve_banner(page, "米津玄师", settings)
            self.assertEqual(banner["source"], photo)
            self.assertNotEqual(banner["scene"], resolve_banner(page, "另一标题", settings)["scene"])
            config = dict(title="米津玄师", site="游戏和谐 Wiki", url="https://ggame.gledos.science/",
                          banner=banner)
            with patch("sitebuild.infobox_banner.read_image", return_value=Image.new("RGBA", (200, 300), "red")) as fetch:
                first, fresh = social_cards.card(config)
                self.assertTrue(fresh)
                self.assertEqual(social_cards.card(config), (first, False))
                fetch.assert_called_once_with(photo)
            with self.assertRaises(ValueError):
                resolve_banner(page, "标题", settings | {"focus": [50, 120]})
            for prefix in ["", "> ![外站](https://example.org/photo.jpg)\n"]:
                page.write_text(f"> [!summary]+ 条目\n{prefix}\n![正文]({photo})\n")
                with self.assertRaises(ValueError):
                    resolve_banner(page, "标题", settings)

    def test_cover_styles(self):
        image = Image.new("RGBA", (400, 400), "#204060")
        plates = {style: background(image, style, (1200, 630)) for style in ("photo", "vinyl", "book")}
        self.assertEqual({plate.size for plate, _ in plates.values()}, {(1200, 630)})
        self.assertEqual(len({plate.tobytes() for plate, _ in plates.values()}), 3)
        self.assertEqual(plates["photo"][1], "#ffffff")
        # 白底照片保留浅底，改用深字。
        canvas, ink = background(Image.new("RGBA", (300, 400), "white"))
        self.assertEqual((canvas.size, canvas.getpixel((10, 10))), ((1240, 400), (255, 255, 255)))
        self.assertNotEqual(ink, "#ffffff")
        for size in [(1240, 400), (1200, 630)]:
            blank = Image.new("RGB", size, "black")
            lettering(blank, "#ffffff", "全球通史", "A Global History:\nFrom Prehistory to the 21st Century", font, fit_title)
            left, top, right, bottom = blank.getbbox()
            self.assertGreaterEqual(left, 48)
            self.assertLess(right, size[0] * .52)
            self.assertLess(bottom, size[1] - 30)
            self.assertGreater(top, 110 if size[1] == 630 else 30)
        with self.assertRaises(ValueError):
            lettering(blank, "#ffffff", "标题", "甲\n乙\n丙", font, fit_title)

    def test_designed_banners(self):
        """每个 full- 横幅的源稿、版本和出处齐全，没有多余源稿，一个场景只给一个条目用。成品在媒体库。"""
        used = [scene[5:] for path in DOCS.rglob("*.md")
                if (scene := str(((read_meta(path) or {}).get("banner") or {}).get("scene", ""))).startswith("full-")]
        self.assertEqual(sorted(used), sorted(set(used)))
        art = ROOT / "art/banners"
        sources = [file.stem for kind in ("*.html", "*.toml") for file in art.glob(kind)]
        self.assertEqual(sorted(used), sorted(sources))
        for name in used:
            with self.subTest(scene=name):
                if (art / f"{name}.toml").is_file():
                    data = tomllib.loads((art / f"{name}.toml").read_text(encoding="utf-8"))
                    self.assertTrue(data["sources"])
                    for line in data["sources"]:
                        self.assertRegex(line, r"^[^|]+ \| https?://\S+$|^本站绘制$")
                else:
                    source = (art / f"{name}.html").read_text(encoding="utf-8")
                    self.assertRegex(source, r'<meta name="source" content="[^"|]+ \| https?://[^"]+">|content="本站绘制">')
                self.assertRegex(versioned(f"full-{name}"), rf"^full-{name}-[0-9a-f]{{8}}(-auto)?$")

    def test_images(self):
        plate = Image.new("RGB", (1200, 630), "navy")
        for scene in ["birch", "full-ajian-1a2b3c4d"]:
            with self.subTest(scene=scene), patch.object(social_cards, "read_media", return_value=plate):
                data = render({"banner": {"scene": scene}, "title": "横幅",
                               "site": "游戏和谐 Wiki", "url": "https://ggame.gledos.science/"})
                with Image.open(BytesIO(data)) as image:
                    self.assertEqual(image.format, "JPEG")
                    self.assertEqual(image.size, (1200, 630))
                    image.verify()


if __name__ == "__main__":
    unittest.main()

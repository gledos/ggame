"""在构建后运行 PYTHONPATH=extensions uv run --with-requirements requirements.txt python scripts/test_social_cards.py。"""
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import social_cards
from banner_assets import resolve_banner

from PIL import Image

from social_cards import TITLE_WIDTH, fit_title, render


class SocialCardTests(unittest.TestCase):
    def test_titles(self):
        for title, rows, clipped in [
            ("Blue Archive", 1, False),
            ("蔚蓝档案国际版与简体中文版的差异", 1, False),
            ("蔚蓝档案（Blue Archive）国际版与简体中文版的角色立绘和剧情差异", 2, False),
            ("Blue Archive Global and Simplified Chinese Editions: Character Artwork and Story Changes", 2, False),
            ("标题" * 40, 2, True),
            ("W" * 100, 2, True),
        ]:
            with self.subTest(title=title):
                face, lines = fit_title(title)
                self.assertEqual(len(lines), rows)
                self.assertEqual(lines[-1].endswith("…"), clipped)
                self.assertTrue(all(face.getlength(line) <= TITLE_WIDTH for line in lines))
                if not clipped:
                    self.assertEqual("".join(lines).replace(" ", ""), title.replace(" ", ""))

    def test_cache(self):
        with TemporaryDirectory() as folder, patch.object(social_cards, "CACHE", Path(folder)):
            config = dict(title="GitHub", site="游戏和谐 Wiki", url="https://ggame.gledos.science/",
                          banner={"scene": "github"})
            first, fresh = social_cards.card(config)
            self.assertTrue(fresh)
            config["banner"]["aliases"] = ["GH"]
            self.assertEqual(social_cards.card(config), (first, False))
            for change in [dict(title="新标题"), dict(banner={"scene": "github", "width": 30})]:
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
            with patch("infobox_banner.read_image", return_value=Image.new("RGBA", (200, 300), "red")) as fetch:
                first, fresh = social_cards.card(config)
                self.assertTrue(fresh)
                self.assertEqual(social_cards.card(config), (first, False))
                fetch.assert_called_once_with(photo)
            for prefix in ["", "> ![外站](https://example.org/photo.jpg)\n"]:
                page.write_text(f"> [!summary]+ 条目\n{prefix}\n![正文]({photo})\n")
                with self.assertRaises(ValueError):
                    resolve_banner(page, "标题", settings)

    def test_cover_styles(self):
        from infobox_banner import background, lettering
        from social_cards import font

        image = Image.new("RGBA", (400, 400), "white")
        record = background(image, "vinyl")
        book = background(image, "book")
        self.assertEqual(record.size, (1240, 400))
        self.assertLess(record.getpixel((1120, 200))[0], 100)
        self.assertNotEqual(book.tobytes(), record.tobytes())
        name = "A Global History:\nFrom Prehistory to the 21st Century"
        label = lettering("全球通史", name, font)
        self.assertIsNotNone(label.crop((0, 139, 558, 190)).getbbox())
        self.assertLess(label.getbbox()[2], label.width)
        with self.assertRaises(ValueError):
            lettering("标题", "甲\n乙\n丙", font)

    def test_images(self):
        for scene in ["birch", "blue-archive", "full-ajian"]:
            with self.subTest(scene=scene):
                data = render({"banner": {"scene": scene}, "title": "横幅",
                               "site": "游戏和谐 Wiki", "url": "https://ggame.gledos.science/"})
                with Image.open(BytesIO(data)) as image:
                    self.assertEqual(image.format, "JPEG")
                    self.assertEqual(image.size, (1200, 630))
                    image.verify()


if __name__ == "__main__":
    unittest.main()

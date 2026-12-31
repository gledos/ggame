import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import tab_group


def pad(data: bytes) -> bytes:
    return data + b"\0" * (-len(data) % 4)


def text16(text: str) -> bytes:
    return struct.pack("<i", len(text)) + pad(text.encode("utf-16-le"))


def record(command: int, body: bytes) -> bytes:
    return struct.pack("<HB", len(body) + 1, command) + body


def page(tab: int, place: int, url: str, title: str) -> bytes:
    body = struct.pack("<ii", tab, place) + struct.pack("<i", len(url)) + pad(url.encode()) + text16(title)
    return record(tab_group.NAVIGATION, struct.pack("<I", len(body)) + body)


def join(tab: int, group: int, has: bool = True) -> bytes:
    return record(tab_group.SET_GROUP, struct.pack("<i4xQQ?7x", tab, group, 9, has))


def name(group: int, title: str) -> bytes:
    body = struct.pack("<QQ", group, 9) + text16(title)
    return record(tab_group.GROUP_NAME, struct.pack("<I", len(body)) + body)


class TabGroupTest(unittest.TestCase):
    def read(self, *records: bytes) -> dict:
        return tab_group.groups(b"SNSS" + struct.pack("<i", 3) + b"".join(records))

    def test_only_open_tabs_of_ggame_groups_in_order(self):
        order = [record(tab_group.SET_TAB_INDEX, struct.pack("<ii", tab, place)) for tab, place in ((1, 5), (2, 3), (3, 4))]
        found = self.read(*order, page(1, 0, "https://a.org/old", "旧页"), page(1, 1, "https://a.org/1", "标题一"),
                          page(2, 0, "https://a.org/2", "标题二"), page(3, 0, "https://a.org/3", "关掉的"), page(4, 0, "https://a.org/4", "别的群组"),
                          page(5, 0, "https://a.org/5", "移出去的"),
                          *(join(tab, 1) for tab in (1, 2, 3, 5)), join(4, 2), join(5, 1, False), name(1, "ggame_甲"), name(2, "私人"),
                          record(tab_group.TAB_CLOSED, struct.pack("<i4xq", 3, 0)))
        self.assertEqual(found, {"ggame_甲": [("https://a.org/2", "标题二"), ("https://a.org/1", "标题一")]})

    def test_going_back_shows_the_selected_page(self):
        found = self.read(page(1, 0, "https://a.org/1", "一"), page(1, 1, "https://a.org/2", "二"),
                          record(tab_group.SELECTED, struct.pack("<ii", 1, 0)), join(1, 1), name(1, "ggame_甲"))
        self.assertEqual(found["ggame_甲"], [("https://a.org/1", "一")])

    def test_half_written_last_record(self):
        self.assertEqual(self.read(page(1, 0, "https://a.org/1", "一"), join(1, 1), name(1, "ggame_甲"), b"\xff\x00\x06ab"),
                         {"ggame_甲": [("https://a.org/1", "一")]})


    def test_no_permission_is_reported(self):
        with patch.object(tab_group.Path, "iterdir", side_effect=PermissionError), patch("sys.argv", ["tab_group.py"]), \
                self.assertRaisesRegex(SystemExit, "没有权限"):
            tab_group.main()

    def test_folders_without_sessions_are_skipped(self):
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "Default/Sessions").mkdir(parents=True)
            (Path(folder) / "Crashpad").mkdir()
            (Path(folder) / "Local State").write_text("")
            (Path(folder) / "Default/Sessions/Session_1").write_bytes(
                b"SNSS" + struct.pack("<i", 3) + page(1, 0, "https://a.org/1", "一") + join(1, 1) + name(1, "ggame_甲"))
            with patch.object(tab_group, "CHROME", Path(folder)):
                self.assertEqual(tab_group.read(), {"ggame_甲": [("https://a.org/1", "一")]})


if __name__ == "__main__":
    unittest.main()

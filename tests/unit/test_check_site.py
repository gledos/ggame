import unittest

import check_site


class FileNames(unittest.TestCase):
    def errors(self, *paths, old=()):
        found = []
        check_site.check_names(paths, set(old), found)
        return found

    def test_safe_names_pass(self):
        self.assertEqual(self.errors("game/看门狗_军团.md", "people/Björk.md", "game/_草稿.md", "software/7-Zip.md", "game/.nav.yml"), [])

    def test_symbols_and_leading_marks_fail(self):
        for name in ("World's_End.md", "FIFA 22.md", "只狼：影逝二度.md", "a(1).md", "a$b.md", "a&b.md", "a＆b.md", "a`b.md", "-a.md"):
            self.assertEqual(len(self.errors(f"game/{name}")), 1, name)
        self.assertEqual(len(self.errors("a b/c.md")), 1)

    def test_old_names_are_kept(self):
        self.assertEqual(self.errors("game/FIFA 22.md", old=["game/FIFA 22.md"]), [])


if __name__ == "__main__":
    unittest.main()

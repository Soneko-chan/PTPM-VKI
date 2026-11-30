import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.parser import ForumParser
from src.database import DatabaseRepository

# Это живые тесты: они всегда ходят в интернет при запуске unittest.
# МЕНЯЙ ЭТИ СТРОКИ, чтобы проверить другую тему.
FORUM_URL = "https://www.python-forum.de/viewtopic.php?p=437437"
P4DA_URL = "https://4pda.to/forum/index.php?showtopic=93526"


class TestLiveForum(unittest.TestCase):
    def _assert_parser_works(self, url: str) -> None:
        parser = ForumParser()
        posts = parser.parse_page(url)

        self.assertGreater(
            len(posts), 0,
            "парсер ничего не нашёл — у форума другая разметка, нужны новые селекторы",
        )
        self.assertTrue(all(p["id"] and p["name"] and p["message"] for p in posts))

        repo = DatabaseRepository(":memory:")
        try:
            saved = parser.save_to_db(posts, repo)
            self.assertGreater(saved, 0)
        finally:
            repo.close()

    def test_parse_live_forum(self):
        self._assert_parser_works(FORUM_URL)

    def test_parse_live_4pda(self):
        self._assert_parser_works(P4DA_URL)


if __name__ == "__main__":
    unittest.main()

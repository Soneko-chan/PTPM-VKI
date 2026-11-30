import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.parser import ForumParser
from src.database import DatabaseRepository

# МЕНЯЙ ТОЛЬКО ЭТИ СТРОКИ: вставь ссылки на темы форумов, которые хочешь распарсить
FORUM_URL = "https://4pda.to/forum/index.php?showtopic=995117"
P4DA_URL = "https://4pda.to/forum/index.php?showtopic=93526"


@unittest.skipUnless(os.getenv("RUN_LIVE_TESTS") == "1",
                     "живой тест: RUN_LIVE_TESTS=1")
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

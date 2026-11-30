import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.parser import ForumParser
from src.database import DatabaseRepository

FORUM_URL = "https://4pda.to/forum/index.php?showtopic=995117"


class TestForumParser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.posts = ForumParser().parse_page(FORUM_URL)

    def test_parse_live_4pda_finds_posts(self):
        self.assertGreater(len(self.posts), 0)

    def test_parse_live_4pda_fields_are_valid(self):
        post = self.posts[0]
        self.assertIsInstance(post["id"], int)
        self.assertTrue(post["name"])
        self.assertTrue(post["message"])

    def test_save_to_db_live_4pda(self):
        repo = DatabaseRepository(":memory:")
        try:
            parser = ForumParser()
            saved = parser.save_to_db(self.posts, repo)
            self.assertGreater(saved, 0)

            first_saved = next(p for p in self.posts if repo.get_by_id(p["id"]))
            row = repo.get_by_id(first_saved["id"])
            self.assertEqual(row["name"], first_saved["name"])
            self.assertEqual(row["message"], first_saved["message"])
        finally:
            repo.close()


if __name__ == "__main__":
    unittest.main()

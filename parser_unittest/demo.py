"""Живой парсинг темы 4PDA.

Запуск:
    python demo.py

Чтобы распарсить другую тему, замени LIVE_URL ниже.
"""

import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from src.parser import ForumParser
from src.database import DatabaseRepository

# МЕНЯЙ ЭТУ ССЫЛКУ: сюда можно подставить любую тему 4PDA
LIVE_URL = "https://4pda.to/forum/index.php?showtopic=93526"

# Поставь 10_000, если хочешь видеть сообщения целиком
PREVIEW_LEN = 120


def crop(text: str) -> str:
    if len(text) <= PREVIEW_LEN:
        return text
    return text[:PREVIEW_LEN] + "... [обрезано]"


def main() -> None:
    parser = ForumParser()

    print(f"Загружаем живой форум: {LIVE_URL}")
    posts = parser.parse_page(LIVE_URL)

    print(f"\n=== ПОСТЫ С ФОРУМА: {len(posts)} ===")
    for i, post in enumerate(posts, 1):
        print(f"\n[{i}]")
        print(f"    id   = {post['id']}")
        print(f"    user = {post['name']}")
        print(f"    text = {crop(post['message'])!r}  (длина {len(post['message'])})")

    repo = DatabaseRepository(":memory:")
    try:
        saved = parser.save_to_db(posts, repo)
        print(f"\n=== СОХРАНЕНО В БД: {saved} из {len(posts)} ===")

        for post in posts[:3]:
            row = repo.get_by_id(post["id"])
            shown = dict(row)
            shown["message"] = crop(shown["message"])
            print(f"\nget_by_id({post['id']}) -> {shown}")

        if posts:
            name = posts[0]["name"]
            rows = repo.get_by_name(name)
            print(f"\nget_by_name({name!r}) -> {len(rows)} запись(и)")
            shown = dict(rows[0])
            shown["message"] = crop(shown["message"])
            print(f"    {shown}")
    finally:
        repo.close()


if __name__ == "__main__":
    main()

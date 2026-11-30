"""Живой парсинг темы 4PDA.

Всё, что видим в консоли, и сами события сохраняются в папку logs/.

Запуск:
    python demo.py

Чтобы распарсить другую тему, замени LIVE_URL ниже.
"""

import json
import logging
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from src.parser import ForumParser
from src.database import DatabaseRepository

# МЕНЯЙ ЭТУ ССЫЛКУ: сюда можно подставить любую тему 4PDA
LIVE_URL = "https://4pda.to/forum/index.php?showtopic=995117"

# Поставь 10_000, если хочешь видеть сообщения целиком в консоли
PREVIEW_LEN = 120

LOG_DIR = os.path.join(ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "parser.log"),
                            encoding="utf-8", mode="w"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("demo")

OUTPUT_LINES = []


def say(line: str = "") -> None:
    """Печатает в консоль и запоминает строку для logs/demo_output.txt."""
    print(line)
    OUTPUT_LINES.append(str(line))


def crop(text: str) -> str:
    if len(text) <= PREVIEW_LEN:
        return text
    return text[:PREVIEW_LEN] + "... [обрезано]"


def dump_files(posts, saved: int) -> None:
    """Пишет полные данные и накопленный вывод в папку logs/."""
    json_path = os.path.join(LOG_DIR, "parsed_posts.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(posts, f, ensure_ascii=False, indent=2)

    txt_path = os.path.join(LOG_DIR, "parsed_posts.txt")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(f"Источник: {LIVE_URL}\n")
        f.write(f"Постов распарсено: {len(posts)}\n")
        f.write(f"Сохранено в БД: {saved}\n\n")
        for i, post in enumerate(posts, 1):
            f.write(f"[{i}]\n")
            f.write(f"  id      = {post['id']}\n")
            f.write(f"  name    = {post['name']}\n")
            f.write(f"  message = {post['message']}\n\n")

    output_path = os.path.join(LOG_DIR, "demo_output.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(OUTPUT_LINES) + "\n")

    log.info("Файлы записаны: %s", LOG_DIR)


def main() -> None:
    log.info("Старт демо. Папка логов: %s", LOG_DIR)

    parser = ForumParser()

    say(f"Загружаем живой форум: {LIVE_URL}")
    log.info("Загрузка страницы: %s", LIVE_URL)

    try:
        posts = parser.parse_page(LIVE_URL)
    except Exception:
        log.exception("Не удалось загрузить или распарсить страницу")
        say("Ошибка — подробности в logs/parser.log")
        dump_files([], 0)
        raise

    log.info("Распарсено постов: %d", len(posts))

    say(f"\n=== ПОСТЫ С ФОРУМА: {len(posts)} ===")
    for i, post in enumerate(posts, 1):
        say(f"\n[{i}]")
        say(f"    id   = {post['id']}")
        say(f"    user = {post['name']}")
        say(f"    text = {crop(post['message'])!r}  (длина {len(post['message'])})")

    repo = DatabaseRepository(":memory:")
    try:
        saved = parser.save_to_db(posts, repo)
        log.info("Сохранено в БД: %d из %d", saved, len(posts))

        say(f"\n=== СОХРАНЕНО В БД: {saved} из {len(posts)} ===")

        saved_posts = []
        skipped_posts = []
        for post in posts:
            (saved_posts if repo.get_by_id(post["id"]) else skipped_posts).append(post)

        if skipped_posts:
            say(f"\n=== НЕ СОХРАНЕНО: {len(skipped_posts)} ===")
            for post in skipped_posts:
                say(
                    f"    id={post['id']} user={post['name']!r} "
                    f"len={len(post['message'])} — дубль или длиннее 8096"
                )
                log.warning(
                    "Пост не сохранён: id=%s name=%r len=%d",
                    post["id"], post["name"], len(post["message"]),
                )

        for post in saved_posts[:3]:
            row = repo.get_by_id(post["id"])
            shown = dict(row)
            shown["message"] = crop(shown["message"])
            say(f"\nget_by_id({post['id']}) -> {shown}")

        if saved_posts:
            name = saved_posts[0]["name"]
            rows = repo.get_by_name(name)
            say(f"\nget_by_name({name!r}) -> {len(rows)} запись(и)")
            shown = dict(rows[0])
            shown["message"] = crop(shown["message"])
            say(f"    {shown}")
    finally:
        repo.close()

    dump_files(posts, saved)

    say(f"\nФайлы записаны в: {LOG_DIR}")
    say("    logs/parser.log        — события с временем")
    say("    logs/demo_output.txt   — то, что видно в консоли")
    say("    logs/parsed_posts.json — все посты целиком (JSON)")
    say("    logs/parsed_posts.txt  — все посты целиком (текст)")


if __name__ == "__main__":
    main()

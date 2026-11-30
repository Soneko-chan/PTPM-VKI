"""Живой парсинг темы 4PDA. Данные — в logs/, консоль — только статус."""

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

LOG_DIR = os.path.join(ROOT, "logs")
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(os.path.join(LOG_DIR, "parser.log"),
                            encoding="utf-8", mode="w"),
    ],
)
log = logging.getLogger("demo")

OUTPUT_LINES = []


def say(line: str = "") -> None:
    print(line)
    OUTPUT_LINES.append(str(line))


def show_files(files) -> None:
    say("Создано/обновлено в logs/:")
    for name, size in files.items():
        say(f"    {name} — {size} B")


def dump_files(posts, saved: int):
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

    for handler in log.handlers:
        handler.flush()

    files = [os.path.join(LOG_DIR, "parser.log"), json_path, txt_path, output_path]
    return {os.path.basename(path): os.path.getsize(path) for path in files}


def main() -> None:
    log.info("Старт демо. Папка логов: %s", LOG_DIR)

    parser = ForumParser()

    log.info("Загрузка страницы: %s", LIVE_URL)
    try:
        posts = parser.parse_page(LIVE_URL)
    except Exception:
        log.exception("Не удалось загрузить или распарсить страницу")
        say("Ошибка — подробности в logs/parser.log")
        show_files(dump_files([], 0))
        raise

    log.info("Распарсено постов: %d", len(posts))

    repo = DatabaseRepository(":memory:")
    try:
        saved = parser.save_to_db(posts, repo)
        skipped = len(posts) - saved
        log.info("Сохранено в БД: %d из %d, пропущено: %d", saved, len(posts), skipped)

        for post in posts:
            if repo.get_by_id(post["id"]) is None:
                log.warning(
                    "Пост не сохранён: id=%s name=%r len=%d",
                    post["id"], post["name"], len(post["message"]),
                )
    finally:
        repo.close()

    say(f"Распарсено: {len(posts)} | сохранено: {saved} | пропущено: {skipped}")
    files = dump_files(posts, saved)
    show_files(files)


if __name__ == "__main__":
    main()

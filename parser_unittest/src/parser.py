import re
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any, Optional


class ForumParser:

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    # Описания поддерживаемых разметок форумов.
    # Парсер пробует их по очереди и берёт первую, где нашёлся хотя бы один
    # корректный пост. Так старые тесты на phpBB-подобную страницу не ломаются.
    LAYOUTS = (
        {
            "name": "phpbb",
            "post": "div.post",
            "id_attr": "data-post-id",
            # phpBB кладёт номер в id="p437431"
            "id_from_element_id": True,
            "author": ("div.author", "a.username"),
            "content": "div.content",
        },
        {
            "name": "4pda",
            "post": "div[data-post]",
            "id_attr": "data-post",
            # номер уже лежит в data-post, из id доставать не нужно
            "id_from_element_id": False,
            "author": ("span.post_nick div.dropdown > a", "span.post_nick a"),
            "content": "div.post_body",
        },
    )

    def __init__(self, headers: Optional[Dict[str, str]] = None, timeout: int = 10):
        self.headers = headers or self.DEFAULT_HEADERS
        self.timeout = timeout

    # ---------- helpers ----------
    @staticmethod
    def _extract_id(post, layout: Dict[str, Any]) -> Optional[int]:
        raw = post.get(layout["id_attr"])

        if raw is None and layout["id_from_element_id"]:
            match = re.search(r"\d+", post.get("id", ""))
            raw = match.group(0) if match else None

        if raw is None:
            return None

        try:
            return int(raw)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _extract_author(post, layout: Dict[str, Any]):
        for selector in layout["author"]:
            element = post.select_one(selector)
            if element:
                return element
        return None

    @staticmethod
    def _clean_name(author_element) -> str:
        name = author_element.get_text(" ", strip=True)
        # 4PDA дописывает к нику служебный значок ᵥ (\u1d65)
        # и иногда ставит перед ним маркер ● (\u25cf)
        return re.sub(r"[\s\u25cf\u1d65]+$", "", name).strip()

    # ---------- core ----------
    def parse_html(self, html: str) -> List[Dict[str, Any]]:
        """Парсит HTML-строку. Вынесен отдельно, чтобы тесты не зависели от сети."""
        soup = BeautifulSoup(html, "html.parser")

        for layout in self.LAYOUTS:
            posts = soup.select(layout["post"])
            if not posts:
                continue

            result: List[Dict[str, Any]] = []
            for post in posts:
                post_id = self._extract_id(post, layout)
                author_el = self._extract_author(post, layout)
                content_el = post.select_one(layout["content"])

                if post_id is None or author_el is None or content_el is None:
                    continue

                result.append({
                    "id": post_id,
                    "name": self._clean_name(author_el),
                    # decode_contents() сохраняет внутреннюю HTML-разметку
                    "message": content_el.decode_contents(),
                })

            # Нашли подходящую разметку и хотя бы один пост — остальные разметки не пробуем
            if result:
                return result

        return []

    def parse_page(self, url: str) -> List[Dict[str, Any]]:
        """Скачивает страницу и парсит её."""
        response = requests.get(url, headers=self.headers, timeout=self.timeout)
        response.raise_for_status()
        return self.parse_html(response.text)

    # ---------- persistence ----------
    def save_to_db(self, parsed_data: List[Dict[str, Any]], repository) -> int:
        saved = 0
        for item in parsed_data:
            try:
                repository.add(item["id"], item["name"], item["message"])
                saved += 1
            except (ValueError, TypeError, KeyError):
                continue
        return saved

import re
from typing import Any, Dict, List, Optional

import requests
from bs4 import BeautifulSoup


class ForumParser:

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7",
    }

    def __init__(self, headers: Optional[Dict[str, str]] = None, timeout: int = 10):
        self.headers = headers or self.DEFAULT_HEADERS
        self.timeout = timeout

    @staticmethod
    def _clean_name(author_element) -> str:
        name = author_element.get_text(" ", strip=True)
        # 4PDA дописывает к нику служебный значок ᵥ
        return re.sub(r"[\s\u25cf\u1d65]+$", "", name).strip()

    def parse_html(self, html: str) -> List[Dict[str, Any]]:
        soup = BeautifulSoup(html, "html.parser")
        result: List[Dict[str, Any]] = []

        for post in soup.select("div[data-post]"):
            raw_id = post.get("data-post")
            author_el = post.select_one("span.post_nick div.dropdown > a")
            content_el = post.select_one("div.post_body")

            if not raw_id or author_el is None or content_el is None:
                continue

            try:
                post_id = int(raw_id)
            except ValueError:
                continue

            result.append({
                "id": post_id,
                "name": self._clean_name(author_el),
                # decode_contents сохраняет внутреннюю HTML-разметку сообщения
                "message": content_el.decode_contents(),
            })

        return result

    def parse_page(self, url: str) -> List[Dict[str, Any]]:
        response = requests.get(url, headers=self.headers, timeout=self.timeout)
        response.raise_for_status()
        return self.parse_html(response.text)

    def save_to_db(self, parsed_data: List[Dict[str, Any]], repository) -> int:
        saved = 0
        for item in parsed_data:
            try:
                repository.add(item["id"], item["name"], item["message"])
                saved += 1
            except (ValueError, TypeError, KeyError):
                continue
        return saved

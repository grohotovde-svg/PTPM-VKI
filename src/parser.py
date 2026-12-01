import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Any


class ForumParser:
    """Класс для парсинга постов/комментариев веб-форума."""

    HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/120.0.0.0 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"
    }

    def fetch_html(self, url: str) -> str:
        """Скачивание HTML-кода по URL с передачей заголовков."""
        response = requests.get(url, headers=self.HEADERS, timeout=10)
        response.raise_for_status()
        return response.text

    def parse_html(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Парсинг HTML-разметки страницы.
        Ищет элементы комментариев (структура: post, post-author, post-message).
        """
        soup = BeautifulSoup(html_content, "lxml")
        results = []

        # Ищем блоки постов (стандартная семантика форумов)
        posts = soup.find_all("div", class_="forum-post")

        for post in posts:
            try:
                # Извлечение ID комментария
                comment_id = int(post.get("data-post-id") or post.get("id", "").replace("post-", ""))

                # Извлечение логина автора
                author_elem = post.find(class_="post-author")
                author = author_elem.get_text(strip=True) if author_elem else "Anonymous"

                # Извлечение текста (с сохранением внутренней HTML-разметки)
                message_elem = post.find(class_="post-message")
                if message_elem:
                    message_html = "".join(str(child) for child in message_elem.children).strip()
                else:
                    message_html = ""

                results.append({
                    "id": comment_id,
                    "name": author,
                    "message": message_html
                })
            except (ValueError, TypeError):
                continue  # Пропускаем повреждённые элементы

        return results

    def parse_page(self, url: str) -> List[Dict[str, Any]]:
        """Полный цикл: загрузка страницы и её парсинг."""
        html = self.fetch_html(url)
        return self.parse_html(html)

    def save_to_db(self, parsed_data: List[Dict[str, Any]], repository) -> int:
        """Сохранение распарсенных данных в БД через репозиторий."""
        saved_count = 0
        for item in parsed_data:
            try:
                if repository.add(item["id"], item["name"], item["message"]):
                    saved_count += 1
            except Exception:
                # Игнорируем дубли или ошибки валидации при массовой вставке
                continue
        return saved_count
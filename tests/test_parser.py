import unittest
from src.parser import ForumParser
from src.database import DatabaseRepository


class TestForumParser(unittest.TestCase):

    # Статический HTML-слепок (фикстура) форума для надежного тестирования
    SAMPLE_HTML = """
    <!DOCTYPE html>
    <html>
    <head><title>Форум разработчиков</title></head>
    <body>
        <div class="forum-topic">
            <div class="forum-post" data-post-id="101">
                <span class="post-author">coder_pro</span>
                <div class="post-message">
                    Всем привет! Как решить проблему с <code>sqlite3</code>?
                </div>
            </div>
            <div class="forum-post" data-post-id="102">
                <span class="post-author">python_guru</span>
                <div class="post-message">
                    Используйте параметризованные запросы: <b>cursor.execute(sql, params)</b>!
                </div>
            </div>
            <div class="forum-post" data-post-id="invalid_id">
                <span class="post-author">spammer</span>
                <div class="post-message">Купите слона!</div>
            </div>
        </div>
    </body>
    </html>
    """

    def setUp(self):
        self.parser = ForumParser()
        self.repo = DatabaseRepository(":memory:")

    def test_parse_html_extracts_correct_fields(self):
        """1. Проверка извлечения ID, логина и сообщения из HTML."""
        data = self.parser.parse_html(self.SAMPLE_HTML)

        # Должно быть извлечено 2 валидных поста (3-й с поврежденным ID отсекается)
        self.assertEqual(len(data), 2)

        # Проверяем первый пост
        self.assertEqual(data[0]["id"], 101)
        self.assertEqual(data[0]["name"], "coder_pro")
        self.assertIn("<code>sqlite3</code>", data[0]["message"])

        # Проверяем второй пост
        self.assertEqual(data[1]["id"], 102)
        self.assertEqual(data[1]["name"], "python_guru")
        self.assertIn("<b>cursor.execute(sql, params)</b>", data[1]["message"])

    def test_parse_html_empty_or_broken(self):
        """2. Обработка пустой страницы или страницы без постов."""
        empty_html = "<html><body><div>Новостная страница без форума</div></body></html>"
        data = self.parser.parse_html(empty_html)
        self.assertEqual(data, [])

    def test_save_to_db_integration(self):
        """3. Интеграция: сохранение распарсенных данных в DatabaseRepository."""
        parsed_data = self.parser.parse_html(self.SAMPLE_HTML)
        saved_count = self.parser.save_to_db(parsed_data, self.repo)

        # Проверяем, что сохранилось ровно 2 записи
        self.assertEqual(saved_count, 2)

        # Проверяем наличие первой записи в базе
        record = self.repo.get_by_id(101)
        self.assertIsNotNone(record)
        self.assertEqual(record["name"], "coder_pro")


if __name__ == "__main__":
    unittest.main()
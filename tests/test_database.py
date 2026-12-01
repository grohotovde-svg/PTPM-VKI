import unittest
import sqlite3
from src.database import DatabaseRepository


class TestDatabaseRepository(unittest.TestCase):

    def setUp(self):
        """Создаем чистую БД в оперативной памяти для каждого теста."""
        self.repo = DatabaseRepository(":memory:")

    # --- ТЕСТЫ ДЛЯ add ---
    def test_add_success(self):
        """1. Успешное добавление корректной записи."""
        result = self.repo.add(1, "ivan_ivanov", "Привет <b>мир</b>!")
        self.assertTrue(result)
        record = self.repo.get_by_id(1)
        self.assertEqual(record["name"], "ivan_ivanov")

    def test_add_duplicate_id_raises_integrity_error(self):
        """2. Попытка добавить запись с уже существующим ID вызывает ошибку."""
        self.repo.add(1, "user1", "Message 1")
        with self.assertRaises(sqlite3.IntegrityError):
            self.repo.add(1, "user2", "Message 2")

    def test_add_invalid_name_length_raises_value_error(self):
        """3. Валидация: превышение лимита в 256 символов для имени."""
        too_long_name = "a" * 257
        with self.assertRaises(ValueError):
            self.repo.add(2, too_long_name, "Some message")

    def test_add_invalid_type_raises_type_error(self):
        """4. Валидация типов данных."""
        with self.assertRaises(TypeError):
            self.repo.add("not_an_int", "user", "msg")

    # --- ТЕСТЫ ДЛЯ get_by_id ---
    def test_get_by_id_found(self):
        """5. Получение существующей записи по ID."""
        self.repo.add(10, "alex", "Тестовый текст")
        record = self.repo.get_by_id(10)
        self.assertIsNotNone(record)
        self.assertEqual(record["id"], 10)
        self.assertEqual(record["name"], "alex")

    def test_get_by_id_not_found_returns_none(self):
        """6. Поиск несуществующего ID возвращает None."""
        self.assertIsNone(self.repo.get_by_id(999))

    # --- ТЕСТЫ ДЛЯ get_by_name ---
    def test_get_by_name_multiple_records(self):
        """7. Получение списка постов одного автора."""
        self.repo.add(1, "author_1", "Пост 1")
        self.repo.add(2, "author_1", "Пост 2")
        self.repo.add(3, "author_2", "Пост другого автора")

        posts = self.repo.get_by_name("author_1")
        self.assertEqual(len(posts), 2)
        self.assertEqual(posts[0]["id"], 1)
        self.assertEqual(posts[1]["id"], 2)

    def test_get_by_name_empty_if_no_records(self):
        """8. Возврат пустого списка, если автор ничего не писал."""
        posts = self.repo.get_by_name("unknown_author")
        self.assertEqual(posts, [])

    # --- ТЕСТЫ ДЛЯ update ---
    def test_update_existing_record_success(self):
        """9. Успешное обновление текста сообщения."""
        self.repo.add(5, "user", "Старый текст")
        success = self.repo.update(5, "Новый <i>обновленный</i> текст")
        self.assertTrue(success)

        updated = self.repo.get_by_id(5)
        self.assertEqual(updated["message"], "Новый <i>обновленный</i> текст")

    def test_update_non_existing_record_returns_false(self):
        """10. Попытка обновить несуществующую запись возвращает False."""
        success = self.repo.update(999, "New message")
        self.assertFalse(success)

    # --- ТЕСТЫ ДЛЯ delete ---
    def test_delete_existing_record_success(self):
        """11. Успешное удаление записи."""
        self.repo.add(7, "user", "Будет удалено")
        success = self.repo.delete(7)
        self.assertTrue(success)
        self.assertIsNone(self.repo.get_by_id(7))

    def test_delete_non_existing_record_returns_false(self):
        """12. Удаление несуществующей записи возвращает False."""
        self.assertFalse(self.repo.delete(888))


if __name__ == "__main__":
    unittest.main()
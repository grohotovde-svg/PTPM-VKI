import sqlite3
from typing import Optional, List, Dict, Any


class DatabaseRepository:
    """Репозиторий для управления комментариями в SQLite."""

    def __init__(self, db_path: str = ":memory:"):
        """
        Инициализация подключения.
        Сохраняем одно постоянное подключение self.conn.
        """
        self.db_path = db_path
        self.conn = sqlite3.connect(self.db_path)
        self.conn.row_factory = sqlite3.Row  # Чтобы получать строки как словари
        self._init_db()

    def _init_db(self) -> None:
        """Создание таблицы comments с ограничениями."""
        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS comments (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    message TEXT NOT NULL
                )
            """)

    def add(self, comment_id: int, username: str, message: str) -> bool:
        """
        Добавление комментария.
        Валидирует типы и длины (name <= 256, message <= 8096).
        """
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            raise TypeError("comment_id должен быть целым числом (int)")
        if not isinstance(username, str) or not isinstance(message, str):
            raise TypeError("username и message должны быть строками (str)")

        if len(username) == 0 or len(username) > 256:
            raise ValueError("Длина username должна быть от 1 до 256 символов")
        if len(message) == 0 or len(message) > 8096:
            raise ValueError("Длина message должна быть от 1 до 8096 символов")

        with self.conn:
            cursor = self.conn.cursor()
            # Проверяем уникальность ID
            cursor.execute("SELECT 1 FROM comments WHERE id = ?", (comment_id,))
            if cursor.fetchone():
                raise sqlite3.IntegrityError(f"Запись с ID {comment_id} уже существует")

            cursor.execute(
                "INSERT INTO comments (id, name, message) VALUES (?, ?, ?)",
                (comment_id, username, message)
            )
            return True

    def get_by_id(self, comment_id: int) -> Optional[Dict[str, Any]]:
        """Получение записи по уникальному ID."""
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            return None

        cursor = self.conn.cursor()
        cursor.execute("SELECT id, name, message FROM comments WHERE id = ?", (comment_id,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

    def get_by_name(self, username: str) -> List[Dict[str, Any]]:
        """Получение всех записей конкретного автора."""
        if not isinstance(username, str):
            return []

        cursor = self.conn.cursor()
        cursor.execute("SELECT id, name, message FROM comments WHERE name = ?", (username,))
        rows = cursor.fetchall()
        return [dict(row) for row in rows]

    def update(self, comment_id: int, new_message: str) -> bool:
        """Изменение текста сообщения существующей записи."""
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            raise TypeError("comment_id должен быть int")
        if not isinstance(new_message, str):
            raise TypeError("new_message должен быть str")

        if len(new_message) == 0 or len(new_message) > 8096:
            raise ValueError("Длина new_message должна быть от 1 до 8096 символов")

        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute(
                "UPDATE comments SET message = ? WHERE id = ?",
                (new_message, comment_id)
            )
            return cursor.rowcount > 0

    def delete(self, comment_id: int) -> bool:
        """Удаление записи по ID."""
        if not isinstance(comment_id, int) or isinstance(comment_id, bool):
            return False

        with self.conn:
            cursor = self.conn.cursor()
            cursor.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
            return cursor.rowcount > 0

    def close(self) -> None:
        """Закрытие соединения с БД."""
        if self.conn:
            self.conn.close()
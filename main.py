from src.database import DatabaseRepository
from src.parser import ForumParser


def main():
    print("=== ДЕМОНСТРАЦИЯ ПАРСЕРА И БАЗЫ ДАННЫХ ===")

    # 1. Инициализируем репозиторий SQLite (в файле forum.db)
    repo = DatabaseRepository("forum.db")
    parser = ForumParser()

    # 2. Имитируем получение HTML-страницы форума
    html_sample = """
    <div class="forum-post" data-post-id="1">
        <span class="post-author">alexander</span>
        <div class="post-message">Отличный пример парсинга на <b>BeautifulSoup</b>!</div>
    </div>
    <div class="forum-post" data-post-id="2">
        <span class="post-author">dmitry</span>
        <div class="post-message">Тестирование через <i>unittest</i> завершено успешно.</div>
    </div>
    """

    print("1. Разбор HTML-структуры...")
    posts = parser.parse_html(html_sample)
    print(f"Извлечено записей: {len(posts)}")

    print("\n2. Сохранение данных в базу данных SQLite...")
    saved = parser.save_to_db(posts, repo)
    print(f"Успешно сохранено новых записей: {saved}")

    print("\n3. Чтение данных из базы через DatabaseRepository:")
    post = repo.get_by_id(1)
    print(f"Пост #1: Автор: {post['name']} | Текст: {post['message']}")

    print("\nГотово! База данных сохранена в 'forum.db'.")


if __name__ == "__main__":
    main()
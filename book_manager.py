"""
Модуль для управления коллекцией книг.
Содержит функции для работы с JSON-файлом и бизнес-логику приложения.
"""

import json
import os

# Имя файла базы данных
DB_FILE = "books.json"


def load_books():
    """
    Загружает список книг из JSON-файла.
    Если файл отсутствует или повреждён — возвращает пустой список.
    """
    # Проверяем, существует ли файл
    if not os.path.exists(DB_FILE):
        return []
    
    try:
        # Открываем файл для чтения с поддержкой UTF-8 (кириллица)
        with open(DB_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (json.JSONDecodeError, IOError):
        # Если файл повреждён или не читается — возвращаем пустой список
        return []


def save_books(books):
    """
    Сохраняет список книг в JSON-файл.
    Форматирует с отступами для читаемости.
    """
    with open(DB_FILE, "w", encoding="utf-8") as file:
        json.dump(books, file, ensure_ascii=False, indent=4)


def validate_book(title, author, year, genre):
    """
    Проверяет корректность данных книги.
    Возвращает список ошибок (пустой, если данные корректны).
    """
    errors = []
    
    # Проверка названия
    if not title.strip():
        errors.append("❌ Название книги не может быть пустым.")
    
    # Проверка автора
    if not author.strip():
        errors.append("❌ Имя автора не может быть пустым.")
    
    # Проверка года (должен быть целым числом)
    try:
        year_int = int(year)
        # Граничная проверка: год не может быть в будущем или слишком древним
        if year_int < 1000 or year_int > 2026:
            errors.append("❌ Год должен быть между 1000 и 2026.")
    except ValueError:
        errors.append("❌ Год издания должен быть целым числом.")
    
    # Проверка жанра
    if not genre.strip():
        errors.append("❌ Жанр не может быть пустым.")
    
    return errors


def add_book(books, title, author, year, genre):
    """
    Добавляет новую книгу в список.
    Не сохраняет в файл (сохранение — отдельно).
    """
    book = {
        "title": title.strip(),
        "author": author.strip(),
        "year": int(year),
        "genre": genre.strip()
    }
    books.append(book)


def delete_book(books, index):
    """
    Удаляет книгу из списка по индексу.
    Проверяет, что индекс корректен.
    """
    if 0 <= index < len(books):
        del books[index]
        return True
    return False


def filter_books(books, query):
    """
    Фильтрует книги по поисковому запросу.
    Ищет совпадения в названии, авторе и жанре.
    """
    if not query:
        return books
    
    query_lower = query.lower()
    filtered = []
    
    for book in books:
        # Поиск по трём полям
        if (query_lower in book['title'].lower() or 
            query_lower in book['author'].lower() or 
            query_lower in book['genre'].lower()):
            filtered.append(book)
    
    return filtered
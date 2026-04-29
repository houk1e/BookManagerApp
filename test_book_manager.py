"""
Тесты для модуля book_manager.
Покрывают позитивные, негативные и граничные случаи.
"""

import pytest
import json
import os
from book_manager import (
    load_books, save_books, validate_book,
    add_book, delete_book, filter_books, DB_FILE
)


# Фикстура: временная БД для тестов
@pytest.fixture
def temp_db():
    """Создаёт временный файл БД и очищает после теста."""
    # Сохраняем оригинальный файл, если он был
    if os.path.exists(DB_FILE):
        os.rename(DB_FILE, DB_FILE + ".backup")
    
    yield  # Выполняем тест
    
    # Восстанавливаем оригинальный файл
    if os.path.exists(DB_FILE):
        os.remove(DB_FILE)
    if os.path.exists(DB_FILE + ".backup"):
        os.rename(DB_FILE + ".backup", DB_FILE)


# Фикстура: тестовые данные
@pytest.fixture
def sample_books():
    return [
        {"title": "Преступление и наказание", "author": "Фёдор Достоевский", "year": 1866, "genre": "Роман"},
        {"title": "Мастер и Маргарита", "author": "Михаил Булгаков", "year": 1967, "genre": "Фантастика"},
        {"title": "1984", "author": "Джордж Оруэлл", "year": 1949, "genre": "Антиутопия"}
    ]


# ========== ТЕСТЫ ==========

# --- Тесты валидации ---
class TestValidation:
    """Позитивные тесты."""
    
    def test_valid_book(self):
        """Корректные данные — ошибок быть не должно."""
        errors = validate_book("Книга", "Автор", "2020", "Фантастика")
        assert len(errors) == 0
    
    def test_empty_title(self):
        """Пустое название — должна быть ошибка."""
        errors = validate_book("", "Автор", "2020", "Фэнтези")
        assert any("Название" in e for e in errors)
    
    def test_empty_author(self):
        """Пустой автор — должна быть ошибка."""
        errors = validate_book("Книга", "", "2020", "Фэнтези")
        assert any("Автор" in e for e in errors)
    
    def test_invalid_year_letters(self):
        """Год с буквами — ошибка."""
        errors = validate_book("Книга", "Автор", "год2020", "Роман")
        assert any("целым числом" in e for e in errors)
    
    def test_invalid_year_too_old(self):
        """Слишком старый год — ошибка."""
        errors = validate_book("Книга", "Автор", "500", "Поэма")
        assert any("1000 и 2026" in e for e in errors)
    
    def test_invalid_year_future(self):
        """Год из будущего — ошибка."""
        errors = validate_book("Книга", "Автор", "2030", "Фантастика")
        assert any("1000 и 2026" in e for e in errors)
    
    def test_empty_genre(self):
        """Пустой жанр — ошибка."""
        errors = validate_book("Книга", "Автор", "2020", "")
        assert any("Жанр" in e for e in errors)
    
    def test_spaces_only(self):
        """Только пробелы — ошибка."""
        errors = validate_book("   ", "Автор", "2020", "Жанр")
        assert any("Название" in e for e in errors)


# --- Тесты CRUD операций ---
class TestCRUD:
    """Тесты добавления и удаления."""
    
    def test_add_book(self, temp_db, sample_books):
        """Добавление книги в список."""
        initial_length = len(sample_books)
        add_book(sample_books, "Новая книга", "Новый автор", "2025", "Детектив")
        assert len(sample_books) == initial_length + 1
        assert sample_books[-1]["title"] == "Новая книга"
    
    def test_add_book_trims_spaces(self, sample_books):
        """Пробелы обрезаются."""
        add_book(sample_books, "  Книга  ", "  Автор  ", "2020", "  Жанр  ")
        last = sample_books[-1]
        assert last["title"] == "Книга"
        assert last["author"] == "Автор"
        assert last["genre"] == "Жанр"
    
    def test_delete_book_valid_index(self, sample_books):
        """Удаление существующей книги."""
        initial_length = len(sample_books)
        result = delete_book(sample_books, 0)
        assert result == True
        assert len(sample_books) == initial_length - 1
    
    def test_delete_book_invalid_index(self, sample_books):
        """Удаление с несуществующим индексом."""
        result = delete_book(sample_books, 999)
        assert result == False
    
    def test_delete_book_negative_index(self, sample_books):
        """Удаление с отрицательным индексом."""
        result = delete_book(sample_books, -1)
        assert result == False


# --- Тесты фильтрации ---
class TestFilter:
    """Тесты поиска и фильтрации."""
    
    def test_filter_by_title(self, sample_books):
        """Поиск по названию."""
        result = filter_books(sample_books, "Преступление")
        assert len(result) == 1
        assert "Преступление" in result[0]["title"]
    
    def test_filter_case_insensitive(self, sample_books):
        """Поиск без учёта регистра."""
        result = filter_books(sample_books, "оруэлл")
        assert len(result) == 1
        assert result[0]["author"] == "Джордж Оруэлл"
    
    def test_filter_no_results(self, sample_books):
        """Поиск несуществующей книги."""
        result = filter_books(sample_books, "qwerty12345")
        assert len(result) == 0
    
    def test_filter_empty_query(self, sample_books):
        """Пустой поиск — возвращаются все книги."""
        result = filter_books(sample_books, "")
        assert len(result) == len(sample_books)


# --- Тесты сохранения/загрузки ---
class TestPersistence:
    """Тесты работы с JSON."""
    
    def test_save_and_load(self, temp_db, sample_books):
        """Сохранение и загрузка данных."""
        save_books(sample_books)
        loaded = load_books()
        assert len(loaded) == len(sample_books)
        assert loaded[0]["title"] == sample_books[0]["title"]
    
    def test_load_empty_file(self, temp_db):
        """Загрузка при отсутствии файла."""
        # Убеждаемся, что файла нет
        if os.path.exists(DB_FILE):
            os.remove(DB_FILE)
        books = load_books()
        assert books == []
    
    def test_load_corrupted_file(self, temp_db):
        """Загрузка повреждённого файла."""
        with open(DB_FILE, "w", encoding="utf-8") as f:
            f.write("это не JSON!!")
        books = load_books()
        assert books == []
        
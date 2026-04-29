"""
Графическое приложение "Менеджер книг".
Использует tkinter для интерфейса и book_manager для логики.
"""

import tkinter as tk
from tkinter import ttk, messagebox
from book_manager import (
    load_books, save_books, validate_book,
    add_book, delete_book, filter_books
)


class BookManagerApp:
    """Главный класс приложения."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("📚 Менеджер книг — Итоговый проект")
        self.root.geometry("850x600")
        self.root.resizable(True, True)
        
        # Загружаем данные из файла
        self.books = load_books()
        
        # Создаём интерфейс
        self.setup_ui()
        
        # Показываем все книги
        self.refresh_table()
    
    def setup_ui(self):
        """Создаёт все элементы интерфейса."""
        
        # --- Заголовок ---
        header = tk.Label(
            self.root, 
            text="📖 Управление коллекцией книг", 
            font=("Arial", 16, "bold")
        )
        header.pack(pady=10)
        
        # --- Фрейм для ввода данных ---
        input_frame = tk.LabelFrame(self.root, text="Добавить новую книгу", padx=10, pady=10)
        input_frame.pack(fill="x", padx=20, pady=5)
        
        # Поля ввода
        tk.Label(input_frame, text="Название:").grid(row=0, column=0, sticky="w", pady=2)
        self.title_entry = tk.Entry(input_frame, width=30)
        self.title_entry.grid(row=0, column=1, padx=5, pady=2)
        
        tk.Label(input_frame, text="Автор:").grid(row=1, column=0, sticky="w", pady=2)
        self.author_entry = tk.Entry(input_frame, width=30)
        self.author_entry.grid(row=1, column=1, padx=5, pady=2)
        
        tk.Label(input_frame, text="Год издания:").grid(row=2, column=0, sticky="w", pady=2)
        self.year_entry = tk.Entry(input_frame, width=10)
        self.year_entry.grid(row=2, column=1, sticky="w", padx=5, pady=2)
        
        tk.Label(input_frame, text="Жанр:").grid(row=3, column=0, sticky="w", pady=2)
        self.genre_entry = tk.Entry(input_frame, width=30)
        self.genre_entry.grid(row=3, column=1, padx=5, pady=2)
        
        # Кнопка добавления
        add_btn = tk.Button(
            input_frame, 
            text="➕ Добавить книгу", 
            command=self.add_book_handler,
            bg="#4CAF50", fg="white", font=("Arial", 10, "bold")
        )
        add_btn.grid(row=4, column=0, columnspan=2, pady=10)
        
        # --- Фрейм для поиска ---
        search_frame = tk.LabelFrame(self.root, text="Поиск и фильтрация", padx=10, pady=10)
        search_frame.pack(fill="x", padx=20, pady=5)
        
        tk.Label(search_frame, text="🔍 Поиск:").pack(side="left", padx=5)
        self.search_entry = tk.Entry(search_frame, width=40)
        self.search_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Привязываем событие ввода текста к фильтрации
        self.search_entry.bind("<KeyRelease>", self.filter_handler)
        
        clear_btn = tk.Button(
            search_frame, 
            text="Очистить", 
            command=self.clear_search
        )
        clear_btn.pack(side="left", padx=5)
        
        # --- Таблица книг ---
        table_frame = tk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=20, pady=5)
        
        # Создаём Treeview (таблицу)
        columns = ("title", "author", "year", "genre")
        self.tree = ttk.Treeview(
            table_frame, 
            columns=columns, 
            show="headings", 
            height=15
        )
        
        # Заголовки столбцов
        self.tree.heading("title", text="Название", anchor="w")
        self.tree.heading("author", text="Автор", anchor="w")
        self.tree.heading("year", text="Год", anchor="center")
        self.tree.heading("genre", text="Жанр", anchor="w")
        
        # Ширина столбцов
        self.tree.column("title", width=250, anchor="w")
        self.tree.column("author", width=200, anchor="w")
        self.tree.column("year", width=80, anchor="center")
        self.tree.column("genre", width=150, anchor="w")
        
        # Полосы прокрутки
        scrollbar_y = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar_x = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # Размещение
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # --- Кнопка удаления ---
        delete_btn = tk.Button(
            self.root, 
            text="🗑️ Удалить выбранную книгу", 
            command=self.delete_book_handler,
            bg="#f44336", fg="white", font=("Arial", 10, "bold")
        )
        delete_btn.pack(pady=10)
        
        # --- Статус ---
        self.status_label = tk.Label(self.root, text="Готово к работе", bd=1, relief="sunken", anchor="w")
        self.status_label.pack(side="bottom", fill="x")
    
    def refresh_table(self, books=None):
        """Обновляет таблицу (показывает все или отфильтрованные книги)."""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Если книги не переданы, показываем все
        if books is None:
            books = self.books
        
        # Заполняем таблицу
        for book in books:
            self.tree.insert("", "end", values=(
                book['title'],
                book['author'],
                book['year'],
                book['genre']
            ))
        
        # Обновляем статус
        total = len(self.books)
        shown = len(books)
        if shown == total:
            self.status_label.config(text=f"📚 Всего книг: {total}")
        else:
            self.status_label.config(text=f"🔍 Показано {shown} из {total} книг")
    
    def add_book_handler(self):
        """Обработчик нажатия кнопки 'Добавить книгу'."""
        # Получаем данные из полей
        title = self.title_entry.get()
        author = self.author_entry.get()
        year = self.year_entry.get()
        genre = self.genre_entry.get()
        
        # Валидация
        errors = validate_book(title, author, year, genre)
        
        if errors:
            # Показываем ошибки
            messagebox.showerror("Ошибка валидации", "\n".join(errors))
            return
        
        # Добавляем книгу
        add_book(self.books, title, author, year, genre)
        
        # Сохраняем в файл
        save_books(self.books)
        
        # Обновляем таблицу с учётом поиска
        query = self.search_entry.get()
        if query:
            filtered = filter_books(self.books, query)
            self.refresh_table(filtered)
        else:
            self.refresh_table()
        
        # Очищаем поля ввода
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.year_entry.delete(0, tk.END)
        self.genre_entry.delete(0, tk.END)
        
        messagebox.showinfo("Успех", f"✅ Книга '{title}' добавлена!")
    
    def delete_book_handler(self):
        """Обработчик нажатия кнопки 'Удалить книгу'."""
        # Получаем выбранный элемент
        selected = self.tree.selection()
        
        if not selected:
            messagebox.showwarning("Предупреждение", "⚠️ Выберите книгу для удаления.")
            return
        
        # Получаем данные выбранной книги
        item = self.tree.item(selected[0])
        book_values = item['values']
        book_title = book_values[0]
        
        # Подтверждение удаления
        confirm = messagebox.askyesno(
            "Подтверждение",
            f"Вы действительно хотите удалить книгу:\n'{book_title}'?"
        )
        
        if not confirm:
            return
        
        # Находим индекс книги в списке
        for i, book in enumerate(self.books):
            if (book['title'] == book_values[0] and 
                book['author'] == book_values[1] and 
                str(book['year']) == str(book_values[2])):
                
                # Удаляем
                delete_book(self.books, i)
                
                # Сохраняем
                save_books(self.books)
                
                # Обновляем таблицу с учётом поиска
                query = self.search_entry.get()
                if query:
                    filtered = filter_books(self.books, query)
                    self.refresh_table(filtered)
                else:
                    self.refresh_table()
                
                messagebox.showinfo("Успех", f"🗑️ Книга '{book_title}' удалена.")
                break
    
    def filter_handler(self, event=None):
        """Обработчик ввода в поле поиска (фильтрация в реальном времени)."""
        query = self.search_entry.get()
        filtered = filter_books(self.books, query)
        self.refresh_table(filtered)
    
    def clear_search(self):
        """Очищает поле поиска и показывает все книги."""
        self.search_entry.delete(0, tk.END)
        self.refresh_table()


# Точка входа
if __name__ == "__main__":
    root = tk.Tk()
    app = BookManagerApp(root)
    root.mainloop()
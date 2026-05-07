import tkinter as tk
from tkinter import ttk, messagebox
import random
import json
import os
from datetime import datetime

# 1. Список предопределённых цитат (текст, автор, тема)
DEFAULT_QUOTES = [
    {"text": "Будь изменением, которое ты хочешь видеть в мире.", "author": "Махатма Ганди", "topic": "Мотивация"},
    {"text": "Жизнь — это то, что с тобой происходит, пока ты строишь планы.", "author": "Джон Леннон", "topic": "Жизнь"},
    {"text": "Воображение важнее знания.", "author": "Альберт Эйнштейн", "topic": "Наука"},
    {"text": "Тот, кто двигает горами, начинает с маленьких камней.", "author": "Конфуций", "topic": "Мудрость"},
    {"text": "Не бойся совершенства — тебе его никогда не достичь.", "author": "Сальвадор Дали", "topic": "Искусство"},
    {"text": "Единственный способ делать великую работу — любить то, что ты делаешь.", "author": "Стив Джобс", "topic": "Успех"},
    {"text": "В двух словах я могу объяснить жизнь: она движется вперёд.", "author": "Роберт Фрост", "topic": "Жизнь"},
    {"text": "Знание — сила.", "author": "Фрэнсис Бэкон", "topic": "Наука"},
    {"text": "Красота спасёт мир.", "author": "Фёдор Достоевский", "topic": "Искусство"},
]

HISTORY_FILE = "quote_history.json"

class QuoteGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Quote Generator")
        self.root.geometry("750x650")
        self.root.resizable(False, False)
        
        # Настройка стилей
        self.root.configure(bg='#f0f0f0')
        
        # Данные
        self.quotes = DEFAULT_QUOTES.copy()
        self.history = []  # каждый элемент: {"text": ..., "author": ..., "topic": ..., "timestamp": ...}
        
        # Загрузка истории из JSON (5. Сохраняйте историю в JSON и загружайте обратно)
        self.load_history()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Обновление выпадающих списков фильтров
        self.update_filter_lists()
    
    def create_widgets(self):
        # Главный фрейм для цитаты
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(padx=20, pady=20, fill='both', expand=True)
        
        # 2. Кнопка «Сгенерировать цитату»
        self.generate_btn = tk.Button(
            main_frame, 
            text="🎲 Сгенерировать цитату", 
            command=self.generate_quote,
            font=('Arial', 12, 'bold'),
            bg='#4CAF50',
            fg='white',
            relief=tk.RAISED,
            padx=20,
            pady=10
        )
        self.generate_btn.pack(pady=10)
        
        # Фрейм для отображения цитаты
        self.quote_frame = tk.Frame(main_frame, bg='white', relief=tk.RAISED, bd=2)
        self.quote_frame.pack(pady=10, fill='both', expand=True)
        
        self.quote_label = tk.Label(
            self.quote_frame, 
            text="Нажмите кнопку, чтобы получить вдохновение ✨",
            font=('Arial', 11, 'italic'),
            wraplength=650,
            justify='center',
            bg='white',
            pady=30
        )
        self.quote_label.pack()
        
        # 4. Реализация фильтрации по автору и теме
        filter_frame = tk.LabelFrame(main_frame, text="🔍 Фильтрация истории", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        filter_frame.pack(pady=10, fill='x')
        
        # Фильтр по автору
        tk.Label(filter_frame, text="Автор:", bg='#f0f0f0').grid(row=0, column=0, padx=5, pady=5, sticky='w')
        self.author_filter = ttk.Combobox(filter_frame, width=30, state='readonly')
        self.author_filter.grid(row=0, column=1, padx=5, pady=5)
        self.author_filter.bind('<<ComboboxSelected>>', lambda e: self.filter_history())
        
        # Фильтр по теме
        tk.Label(filter_frame, text="Тема:", bg='#f0f0f0').grid(row=0, column=2, padx=5, pady=5, sticky='w')
        self.topic_filter = ttk.Combobox(filter_frame, width=30, state='readonly')
        self.topic_filter.grid(row=0, column=3, padx=5, pady=5)
        self.topic_filter.bind('<<ComboboxSelected>>', lambda e: self.filter_history())
        
        # Кнопка сброса фильтров
        self.reset_btn = tk.Button(
            filter_frame, 
            text="🔄 Сбросить фильтры", 
            command=self.reset_filters,
            bg='#FF9800',
            fg='white',
            font=('Arial', 9, 'bold')
        )
        self.reset_btn.grid(row=0, column=4, padx=10, pady=5)
        
        # 3. Отображение истории сгенерированных цитат в виде списка
        history_frame = tk.LabelFrame(main_frame, text="📜 История цитат", font=('Arial', 10, 'bold'), bg='#f0f0f0')
        history_frame.pack(pady=10, fill='both', expand=True)
        
        # Создание списка с прокруткой
        scrollbar = tk.Scrollbar(history_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.history_listbox = tk.Listbox(
            history_frame,
            yscrollcommand=scrollbar.set,
            font=('Arial', 9),
            height=12,
            relief=tk.SUNKEN,
            bg='white',
            selectmode=tk.SINGLE
        )
        self.history_listbox.pack(side=tk.LEFT, fill='both', expand=True, padx=5, pady=5)
        scrollbar.config(command=self.history_listbox.yview)
        
        # Статусная строка
        self.status_label = tk.Label(main_frame, text="Готов к работе", bg='#f0f0f0', fg='#666', font=('Arial', 8))
        self.status_label.pack(pady=5)
    
    def update_filter_lists(self):
        """Обновление списков для фильтрации"""
        authors = sorted(set(quote['author'] for quote in self.quotes))
        topics = sorted(set(quote['topic'] for quote in self.quotes))
        
        self.author_filter['values'] = ['Все'] + authors
        self.topic_filter['values'] = ['Все'] + topics
        
        # Установка значений по умолчанию
        if not self.author_filter.get():
            self.author_filter.set('Все')
        if not self.topic_filter.get():
            self.topic_filter.set('Все')
    
    def generate_quote(self):
        """Генерация случайной цитаты и добавление в историю"""
        if self.quotes:
            # Выбор случайной цитаты
            random_quote = random.choice(self.quotes)
            
            # Отображение цитаты
            quote_text = f"«{random_quote['text']}»\n\n— {random_quote['author']}\n📚 Тема: {random_quote['topic']}"
            self.quote_label.config(text=quote_text)
            
            # Добавление в историю с временной меткой
            history_entry = {
                'text': random_quote['text'],
                'author': random_quote['author'],
                'topic': random_quote['topic'],
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            self.history.append(history_entry)
            
            # Сохранение истории в JSON (5)
            self.save_history()
            
            # Обновление отображения истории
            self.filter_history()
            
            self.status_label.config(text=f"✅ Цитата добавлена в историю")
        else:
            messagebox.showwarning("Нет цитат", "Сначала добавьте цитаты!")
    
    def filter_history(self):
        """Фильтрация истории по автору и теме"""
        # Получение выбранных фильтров
        selected_author = self.author_filter.get()
        selected_topic = self.topic_filter.get()
        
        # Очистка списка
        self.history_listbox.delete(0, tk.END)
        
        # Фильтрация
        filtered_history = self.history
        if selected_author != 'Все':
            filtered_history = [item for item in filtered_history if item['author'] == selected_author]
        if selected_topic != 'Все':
            filtered_history = [item for item in filtered_history if item['topic'] == selected_topic]
        
        # Отображение отфильтрованной истории
        if filtered_history:
            for item in filtered_history:
                display_text = f"[{item['timestamp']}] {item['author']}: {item['text'][:60]}... (Тема: {item['topic']})"
                self.history_listbox.insert(tk.END, display_text)
            
            # Подсветка если есть фильтры
            if selected_author != 'Все' or selected_topic != 'Все':
                self.status_label.config(text=f"🔍 Найдено: {len(filtered_history)} цитат (Фильтр: автор={selected_author}, тема={selected_topic})")
            else:
                self.status_label.config(text=f"📚 Всего цитат в истории: {len(self.history)}")
        else:
            self.history_listbox.insert(tk.END, "Нет цитат, соответствующих фильтрам")
            self.status_label.config(text="🔍 Ничего не найдено")
    
    def reset_filters(self):
        """Сброс всех фильтров"""
        self.author_filter.set('Все')
        self.topic_filter.set('Все')
        self.filter_history()
        self.status_label.config(text="✅ Фильтры сброшены")
    
    def save_history(self):
        """5. Сохранение истории в JSON"""
        try:
            with open(HISTORY_FILE, 'w', encoding='utf-8') as file:
                json.dump(self.history, file, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения истории: {e}")
    
    def load_history(self):
        """5. Загрузка истории из JSON"""
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r', encoding='utf-8') as file:
                    self.history = json.load(file)
            except Exception as e:
                print(f"Ошибка загрузки истории: {e}")
                self.history = []
        else:
            self.history = []

# Запуск приложения
if __name__ == "__main__":
    root = tk.Tk()
    app = QuoteGeneratorApp(root)
    root.mainloop()
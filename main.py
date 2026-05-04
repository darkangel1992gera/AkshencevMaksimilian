import random
import json
import os
from tkinter import *
from tkinter import ttk, messagebox

class TaskGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Task Generator")
        self.root.geometry("600x500")
        self.root.resizable(False, False)

        # Предопределённые задачи
        self.default_tasks = [
            {"name": "Прочитать статью про Python", "type": "учёба"},
            {"name": "Сделать зарядку 15 минут", "type": "спорт"},
            {"name": "Ответить на email по работе", "type": "работа"},
            {"name": "Изучить новый модуль", "type": "учёба"},
            {"name": "Приседания 3x15", "type": "спорт"},
            {"name": "Составить отчёт", "type": "работа"},
            {"name": "Посмотреть вебинар", "type": "учёба"},
            {"name": "Пробежка 2 км", "type": "спорт"},
            {"name": "Запланировать задачи на неделю", "type": "работа"}
        ]

        # Загрузка истории из файла
        self.history_file = "task_history.json"
        self.history = self.load_history()

        # UI элементы
        self.create_widgets()

        # Отображение истории при старте
        self.refresh_history_display()

    def create_widgets(self):
        # Рамка для генерации задачи
        frame_generate = LabelFrame(self.root, text="Генерация задачи", padx=10, pady=10)
        frame_generate.pack(pady=10, padx=10, fill="x")

        self.btn_generate = Button(frame_generate, text="Сгенерировать задачу", 
                                   command=self.generate_task, bg="lightblue", font=("Arial", 12))
        self.btn_generate.pack(pady=5)

        self.label_task = Label(frame_generate, text="Здесь появится задача", 
                                font=("Arial", 14, "bold"), fg="green")
        self.label_task.pack(pady=10)

        # Рамка для фильтрации
        frame_filter = LabelFrame(self.root, text="Фильтр по типу", padx=10, pady=10)
        frame_filter.pack(pady=5, padx=10, fill="x")

        self.filter_var = StringVar(value="все")
        filter_options = ["все", "учёба", "спорт", "работа"]
        for option in filter_options:
            Radiobutton(frame_filter, text=option.capitalize(), variable=self.filter_var, 
                       value=option, command=self.refresh_history_display).pack(side=LEFT, padx=10)

        # Рамка для истории
        frame_history = LabelFrame(self.root, text="История задач", padx=10, pady=10)
        frame_history.pack(pady=10, padx=10, fill="both", expand=True)

        # Таблица истории
        columns = ("№", "Задача", "Тип", "Время")
        self.tree = ttk.Treeview(frame_history, columns=columns, show="headings", height=12)
        self.tree.heading("№", text="№")
        self.tree.heading("Задача", text="Задача")
        self.tree.heading("Тип", text="Тип")
        self.tree.heading("Время", text="Время генерации")
        self.tree.column("№", width=40)
        self.tree.column("Задача", width=250)
        self.tree.column("Тип", width=80)
        self.tree.column("Время", width=150)
        self.tree.pack(side=LEFT, fill="both", expand=True)

        scrollbar = Scrollbar(frame_history, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side=RIGHT, fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Рамка для добавления новой задачи
        frame_add = LabelFrame(self.root, text="Добавить новую задачу", padx=10, pady=10)
        frame_add.pack(pady=10, padx=10, fill="x")

        Label(frame_add, text="Название задачи:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.new_task_name = Entry(frame_add, width=30)
        self.new_task_name.grid(row=0, column=1, padx=5, pady=5)

        Label(frame_add, text="Тип (учёба/спорт/работа):").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.new_task_type = ttk.Combobox(frame_add, values=["учёба", "спорт", "работа"], width=27)
        self.new_task_type.grid(row=1, column=1, padx=5, pady=5)

        btn_add = Button(frame_add, text="Добавить задачу", command=self.add_new_task, bg="lightgreen")
        btn_add.grid(row=2, column=0, columnspan=2, pady=10)

        # Кнопка очистки истории
        btn_clear = Button(self.root, text="Очистить историю", command=self.clear_history, 
                          bg="lightcoral", fg="white")
        btn_clear.pack(pady=5)

    def generate_task(self):
        """Выбирает случайную задачу из списка всех доступных задач"""
        # Собираем все задачи (умолчания + добавленные пользователем)
        all_tasks = self.default_tasks.copy()
        # Загружаем пользовательские задачи из файла, если есть
        custom_file = "custom_tasks.json"
        if os.path.exists(custom_file):
            with open(custom_file, "r", encoding="utf-8") as f:
                custom_tasks = json.load(f)
                all_tasks.extend(custom_tasks)

        if not all_tasks:
            messagebox.showwarning("Нет задач", "Добавьте хотя бы одну задачу!")
            return

        selected_task = random.choice(all_tasks)
        self.label_task.config(text=f"🎯 {selected_task['name']}")

        # Добавляем в историю
        from datetime import datetime
        task_entry = {
            "name": selected_task["name"],
            "type": selected_task["type"],
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        self.history.append(task_entry)
        self.save_history()
        self.refresh_history_display()

    def refresh_history_display(self):
        """Обновляет отображение истории с учётом фильтра"""
        for item in self.tree.get_children():
            self.tree.delete(item)

        filter_type = self.filter_var.get()
        filtered_history = self.history
        if filter_type != "все":
            filtered_history = [task for task in self.history if task["type"] == filter_type]

        for idx, task in enumerate(filtered_history[::-1], 1):  # Обратный порядок (новые сверху)
            self.tree.insert("", "end", values=(idx, task["name"], task["type"], task["time"]))

    def add_new_task(self):
        """Добавляет новую задачу (пользовательскую) в отдельный файл"""
        name = self.new_task_name.get().strip()
        task_type = self.new_task_type.get()

        # Проверка корректности ввода
        if not name:
            messagebox.showerror("Ошибка", "Название задачи не может быть пустым!")
            return
        if task_type not in ["учёба", "спорт", "работа"]:
            messagebox.showerror("Ошибка", "Выберите корректный тип задачи!")
            return

        # Загружаем существующие пользовательские задачи
        custom_file = "custom_tasks.json"
        if os.path.exists(custom_file):
            with open(custom_file, "r", encoding="utf-8") as f:
                custom_tasks = json.load(f)
        else:
            custom_tasks = []

        custom_tasks.append({"name": name, "type": task_type})

        with open(custom_file, "w", encoding="utf-8") as f:
            json.dump(custom_tasks, f, ensure_ascii=False, indent=4)

        messagebox.showinfo("Успех", f"Задача '{name}' добавлена!")
        self.new_task_name.delete(0, END)
        self.new_task_type.set("")

    def load_history(self):
        """Загружает историю из JSON файла"""
        if os.path.exists(self.history_file):
            with open(self.history_file, "r", encoding="utf-8") as f:
                return json.load(f)
        return []

    def save_history(self):
        """Сохраняет историю в JSON файл"""
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=4)

    def clear_history(self):
        """Очищает историю"""
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить всю историю?"):
            self.history = []
            self.save_history()
            self.refresh_history_display()
            self.label_task.config(text="История очищена")

if __name__ == "__main__":
    root = Tk()
    app = TaskGenerator(root)
    root.mainloop()
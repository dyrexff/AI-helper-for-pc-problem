import customtkinter as ctk
from tkinter import scrolledtext
import json
import threading
from groq_api import diagnose_pc_problem
import pyperclip

# ============================================
# НАСТРОЙКИ ТЕМЫ И ЦВЕТОВ
# ============================================
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class PCDiagnosticApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Настройки окна
        self.title("PC Diagnostic AI Assistant")
        self.geometry("900x700")
        self.resizable(False, False)

        # Анимация появления окна
        self.attributes('-alpha', 0.0)
        self.fade_in()

        self.create_widgets()

    def fade_in(self):
        """Плавная анимация появления окна"""
        alpha = self.attributes('-alpha')
        if alpha < 1.0:
            alpha += 0.05
            self.attributes('-alpha', alpha)
            self.after(20, self.fade_in)

    def create_widgets(self):
        # ============================================
        # ЗАГОЛОВОК
        # ============================================
        title_label = ctk.CTkLabel(
            self,
            text="🔧 PC Diagnostic AI Assistant",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        title_label.pack(pady=20)

        # ============================================
        # ОСНОВНОЙ КОНТЕЙНЕР С ПРОКРУТКОЙ
        # ============================================
        main_frame = ctk.CTkScrollableFrame(self, width=850, height=550)
        main_frame.pack(pady=10, padx=20, fill="both", expand=True)

        # ============================================
        # ПОЛЕ ВВОДА СИМПТОМОВ
        # ============================================
        symptom_label = ctk.CTkLabel(
            main_frame,
            text="Опишите проблему:",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        symptom_label.pack(anchor="w", padx=20, pady=(10, 5))

        # ПЕРЕМЕННАЯ ДЛЯ ПЕРЕДАЧИ В НЕЙРОНКУ: self.symptom_text
        self.symptom_text = ctk.CTkTextbox(
            main_frame,
            width=800,
            height=100,
            font=ctk.CTkFont(size=14)
        )
        self.symptom_text.pack(padx=20, pady=5)

        # Добавляем placeholder текст (серый)
        placeholder = "Например: Компьютер не включается, горит красная лампочка, странный шум вентиляторов..\n\nP.S. Пытайтесь указать как можно больше известной вам информации. Подробно описывайте проблему."
        self.symptom_text.insert("1.0", placeholder)
        self.symptom_text.configure(text_color="gray50")

        # Убираем placeholder при клике
        def on_focus_in(event):
            if self.symptom_text.get("1.0", "end-1c") == placeholder:
                self.symptom_text.delete("1.0", "end")
                self.symptom_text.configure(text_color="white")

        # Возвращаем placeholder если поле пустое
        def on_focus_out(event):
            if not self.symptom_text.get("1.0", "end-1c").strip():
                self.symptom_text.insert("1.0", placeholder)
                self.symptom_text.configure(text_color="gray50")

        self.symptom_text.bind("<FocusIn>", on_focus_in)
        self.symptom_text.bind("<FocusOut>", on_focus_out)

        # Включаем копирование/вставку через контекстное меню
        self.symptom_text.bind("<Button-3>", lambda e: self._show_context_menu(e, self.symptom_text))

        # ============================================
        # СЕКЦИЯ КОМПЛЕКТУЮЩИХ
        # ============================================
        components_label = ctk.CTkLabel(
            main_frame,
            text="Выберите комплектующие:",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        components_label.pack(anchor="w", padx=20, pady=(20, 10))

        # Контейнер для комплектующих (2 колонки)
        components_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        components_frame.pack(padx=20, pady=5, fill="x")

        # Левая колонка
        left_column = ctk.CTkFrame(components_frame, fg_color="transparent")
        left_column.pack(side="left", fill="both", expand=True, padx=10)

        # Правая колонка
        right_column = ctk.CTkFrame(components_frame, fg_color="transparent")
        right_column.pack(side="right", fill="both", expand=True, padx=10)

        # ПЕРЕМЕННАЯ ДЛЯ ПЕРЕДАЧИ В НЕЙРОНКУ: self.selected_cpu
        cpu_label = ctk.CTkLabel(left_column, text="Процессор:", font=ctk.CTkFont(size=14))
        cpu_label.pack(anchor="w", pady=(5, 2))
        self.selected_cpu = ctk.CTkEntry(
            left_column,
            width=380,
            height=35,
            font=ctk.CTkFont(size=13),
            placeholder_text="Например: Intel Core i5-12400F"
        )
        self.selected_cpu.pack(pady=5)

        # ПЕРЕМЕННАЯ ДЛЯ ПЕРЕДАЧИ В НЕЙРОНКУ: self.selected_gpu
        gpu_label = ctk.CTkLabel(right_column, text="Видеокарта:", font=ctk.CTkFont(size=14))
        gpu_label.pack(anchor="w", pady=(5, 2))
        self.selected_gpu = ctk.CTkEntry(
            right_column,
            width=380,
            height=35,
            font=ctk.CTkFont(size=13),
            placeholder_text="Например: NVIDIA RTX 3060"
        )
        self.selected_gpu.pack(pady=5)

        # ПЕРЕМЕННАЯ ДЛЯ ПЕРЕДАЧИ В НЕЙРОНКУ: self.selected_ram
        ram_label = ctk.CTkLabel(left_column, text="Оперативная память:", font=ctk.CTkFont(size=14))
        ram_label.pack(anchor="w", pady=(5, 2))
        self.selected_ram = ctk.CTkEntry(
            left_column,
            width=380,
            height=35,
            font=ctk.CTkFont(size=13),
            placeholder_text="Например: 16GB DDR4 3200MHz"
        )
        self.selected_ram.pack(pady=5)

        # ПЕРЕМЕННАЯ ДЛЯ ПЕРЕДАЧИ В НЕЙРОНКУ: self.selected_motherboard
        mb_label = ctk.CTkLabel(right_column, text="Материнская плата:", font=ctk.CTkFont(size=14))
        mb_label.pack(anchor="w", pady=(5, 2))
        self.selected_motherboard = ctk.CTkEntry(
            right_column,
            width=380,
            height=35,
            font=ctk.CTkFont(size=13),
            placeholder_text="Например: ASUS TUF B550M-PLUS"
        )
        self.selected_motherboard.pack(pady=5)

        # ПЕРЕМЕННАЯ ДЛЯ ПЕРЕДАЧИ В НЕЙРОНКУ: self.selected_psu
        psu_label = ctk.CTkLabel(left_column, text="Блок питания:", font=ctk.CTkFont(size=14))
        psu_label.pack(anchor="w", pady=(5, 2))
        self.selected_psu = ctk.CTkEntry(
            left_column,
            width=380,
            height=35,
            font=ctk.CTkFont(size=13),
            placeholder_text="Например: 650W 80+ Bronze"
        )
        self.selected_psu.pack(pady=5)

        # ПЕРЕМЕННАЯ ДЛЯ ПЕРЕДАЧИ В НЕЙРОНКУ: self.selected_storage
        storage_label = ctk.CTkLabel(right_column, text="Накопитель:", font=ctk.CTkFont(size=14))
        storage_label.pack(anchor="w", pady=(5, 2))
        self.selected_storage = ctk.CTkEntry(
            right_column,
            width=380,
            height=35,
            font=ctk.CTkFont(size=13),
            placeholder_text="Например: Samsung 970 EVO 500GB"
        )
        self.selected_storage.pack(pady=5)

        # ============================================
        # КНОПКА ДИАГНОСТИКИ
        # ============================================
        diagnose_button = ctk.CTkButton(
            main_frame,
            text="🔍 Диагностировать проблему",
            font=ctk.CTkFont(size=16, weight="bold"),
            height=45,
            command=self.diagnose,
            fg_color="#1f6aa5",
            hover_color="#144870"
        )
        diagnose_button.pack(pady=20)

        # ============================================
        # ОБЛАСТЬ ВЫВОДА РЕЗУЛЬТАТА
        # ============================================
        result_label = ctk.CTkLabel(
            main_frame,
            text="Результат диагностики:",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        result_label.pack(anchor="w", padx=20, pady=(10, 5))

        # ПЕРЕМЕННАЯ ДЛЯ ВЫВОДА ОТВЕТА ОТ НЕЙРОНКИ: self.result_text
        self.result_text = ctk.CTkTextbox(
            main_frame,
            width=800,
            height=150,
            font=ctk.CTkFont(size=13)
        )
        self.result_text.pack(padx=20, pady=5)
        self.result_text.insert("1.0", "Здесь появится диагноз и решение проблемы...")
        self.result_text.configure(state="disabled")

        # Включаем копирование через контекстное меню
        self.result_text.bind("<Button-3>", lambda e: self._show_context_menu(e, self.result_text))

    def _show_context_menu(self, event, textbox):
        """Показывает контекстное меню для копирования/вставки"""
        import tkinter as tk

        menu = tk.Menu(self, tearoff=0)

        # Копировать
        menu.add_command(label="Копировать", command=lambda: self._copy_text(textbox))

        # Вставить (проверяем через try/except)
        try:
            # Пытаемся вставить - если textbox disabled, будет ошибка
            menu.add_command(label="Вставить", command=lambda: self._paste_text(textbox))
        except:
            pass

        # Выделить всё
        menu.add_command(label="Выделить всё", command=lambda: self._select_all(textbox))

        menu.post(event.x_root, event.y_root)

    def _copy_text(self, textbox):
        """Копирует выделенный текст в буфер обмена через pyperclip"""
        try:
            selected_text = textbox.selection_get()
            pyperclip.copy(selected_text)
        except:
            # Если ничего не выделено, копируем весь текст
            try:
                all_text = textbox.get("1.0", "end-1c")
                pyperclip.copy(all_text)
            except:
                pass

    def _paste_text(self, textbox):
        """Вставляет текст из буфера обмена"""
        try:
            text = self.clipboard_get()
            textbox.insert("insert", text)
        except:
            pass

    def _select_all(self, textbox):
        """Выделяет весь текст"""
        textbox.tag_add("sel", "1.0", "end")

    def diagnose(self):
        """
        ГЛАВНАЯ ФУНКЦИЯ ДЛЯ ДИАГНОСТИКИ
        Здесь собираются все данные и отправляются в нейронку
        """
        # Собираем все данные для отправки в AI
        symptom = self.symptom_text.get("1.0", "end-1c")
        cpu = self.selected_cpu.get()
        gpu = self.selected_gpu.get()
        ram = self.selected_ram.get()
        motherboard = self.selected_motherboard.get()
        psu = self.selected_psu.get()
        storage = self.selected_storage.get()

        # ФОРМИРУЕМ ДАННЫЕ ДЛЯ ОТПРАВКИ В НЕЙРОНКУ
        components = {
            "cpu": cpu,
            "gpu": gpu,
            "ram": ram,
            "motherboard": motherboard,
            "psu": psu,
            "storage": storage
        }

        # Показываем индикатор загрузки
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", "⏳ Диагностирую проблему...\n\nОтправка данных в Groq AI...\nПожалуйста, подождите...")
        self.result_text.configure(state="disabled")

        # Запускаем диагностику в отдельном потоке чтобы GUI не зависал
        thread = threading.Thread(target=self._run_diagnosis, args=(symptom, components))
        thread.daemon = True
        thread.start()

    def _run_diagnosis(self, symptom, components):
        """
        Выполняет диагностику в отдельном потоке
        """
        # Вызываем Groq API
        diagnosis = diagnose_pc_problem(symptom, components)

        # Обновляем GUI с результатом (через after для безопасности потоков)
        self.after(0, self._update_result, diagnosis)

    def _update_result(self, diagnosis):
        """
        Обновляет результат в GUI
        """
        self.result_text.configure(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", diagnosis)
        self.result_text.configure(state="disabled")

# ============================================
# ЗАПУСК ПРИЛОЖЕНИЯ
# ============================================
if __name__ == "__main__":
    app = PCDiagnosticApp()
    app.mainloop()
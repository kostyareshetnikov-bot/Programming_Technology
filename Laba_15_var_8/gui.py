"""Графический интерфейс справочника контактов (CustomTkinter).

Вся логика (проверка, поиск, изменение, работа с файлом) берётся
из main.py — интерфейс только вызывает эти функции и показывает
результат. Запуск: python gui.py
"""

import tkinter as tk
from tkinter import messagebox, ttk

import customtkinter as ctk

from main import (ContactError, add_contact, delete_contact, format_phone,
                  load_contacts, normalize_phone, save_contacts,
                  search_contacts, update_contact)

FONT_FAMILY = "Segoe UI"

# Цвета для двух тем: (светлая, тёмная)
COLORS = {
    "bg": ("#ECEAE4", "#1E2124"),
    "panel": ("#F7F6F2", "#272B2F"),
    "text": ("#1F2328", "#E6E6E3"),
    "muted": ("#6B6F73", "#9AA0A6"),
    "accent": ("#1F6F5C", "#2F8F77"),
    "accent_hover": ("#185A4A", "#277A65"),
    "danger": ("#B3412E", "#C2523F"),
    "danger_hover": ("#963524", "#A84433"),
    "ok": ("#1F6F5C", "#5CC2A0"),
    "row_alt": ("#EFEDE7", "#2D3236"),
    "select": ("#CFE3DC", "#2F4A43"),
    "disabled": ("#DCDAD4", "#33383C"),
}


def pick(name):
    """Цвет для текущей темы."""
    light, dark = COLORS[name]
    return dark if ctk.get_appearance_mode() == "Dark" else light


def set_entry(entry, value):
    """Записывает текст в поле, не ломая подсказку (placeholder).

    CTkEntry.get() возвращает "", пока показана подсказка, поэтому
    очищаем поле, только если в нём есть настоящий текст.
    """
    if entry.get():
        entry.delete(0, "end")
    if value:
        entry.insert(0, value)


class ContactsApp(ctk.CTk):

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        self.title("Справочник контактов")
        self.geometry("960x580")
        self.minsize(760, 480)
        self.configure(fg_color=COLORS["bg"])

        self.selected = None  # имя выбранного контакта
        try:
            self.contacts = load_contacts()
            load_error = None
        except ValueError as error:
            self.contacts = {}
            load_error = str(error)

        self.font = ctk.CTkFont(FONT_FAMILY, 14)
        self.font_bold = ctk.CTkFont(FONT_FAMILY, 14, "bold")
        self.font_title = ctk.CTkFont(FONT_FAMILY, 22, "bold")
        self.font_small = ctk.CTkFont(FONT_FAMILY, 12)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_header()
        self._build_table()
        self._build_form()
        self._build_status()
        self._style_table()
        self._bind_keys()

        self.refresh_table()
        if load_error:
            messagebox.showerror("Ошибка загрузки", load_error)
            self.set_status("Файл повреждён, открыт пустой справочник", True)
        else:
            self.set_status(f"Загружено контактов: {len(self.contacts)}")

    # ---------- построение интерфейса ----------

    def _build_header(self):
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew",
                    padx=20, pady=(16, 8))
        header.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(header, text="Справочник контактов",
                     font=self.font_title,
                     text_color=COLORS["text"]).grid(row=0, column=0,
                                                     sticky="w")
        self.count_label = ctk.CTkLabel(header, text="",
                                        font=self.font_small,
                                        text_color=COLORS["muted"])
        self.count_label.grid(row=0, column=1, sticky="w", padx=14,
                              pady=(6, 0))

        self.theme_switch = ctk.CTkSegmentedButton(
            header, values=["Тёмная", "Светлая"], font=self.font_small,
            command=self.change_theme,
            selected_color=COLORS["accent"],
            selected_hover_color=COLORS["accent_hover"])
        self.theme_switch.set("Тёмная")
        self.theme_switch.grid(row=0, column=2, sticky="e")

    def _build_table(self):
        left = ctk.CTkFrame(self, fg_color=COLORS["panel"], corner_radius=8)
        left.grid(row=1, column=0, sticky="nsew", padx=(20, 10), pady=8)
        left.grid_columnconfigure(0, weight=1)
        left.grid_rowconfigure(1, weight=1)

        self.search_entry = ctk.CTkEntry(
            left, font=self.font, height=36,
            placeholder_text="Поиск по имени или цифрам номера")
        self.search_entry.grid(row=0, column=0, columnspan=2, sticky="ew",
                               padx=12, pady=12)
        self.search_entry.bind("<KeyRelease>",
                               lambda _: self.refresh_table())

        self.tree = ttk.Treeview(left, columns=("name", "phone"),
                                 show="headings", selectmode="browse",
                                 style="Contacts.Treeview")
        self.tree.heading("name", text="Имя", anchor="w")
        self.tree.heading("phone", text="Телефон", anchor="w")
        self.tree.column("name", width=240, anchor="w")
        self.tree.column("phone", width=180, anchor="w")
        self.tree.grid(row=1, column=0, sticky="nsew", padx=(12, 0),
                       pady=(0, 12))
        self.tree.bind("<<TreeviewSelect>>", self.on_select)
        self.tree.bind("<Button-1>", self.on_tree_click, add="+")

        scroll = ctk.CTkScrollbar(left, command=self.tree.yview)
        scroll.grid(row=1, column=1, sticky="ns", padx=(2, 8), pady=(0, 12))
        self.tree.configure(yscrollcommand=scroll.set)

        self.empty_label = ctk.CTkLabel(left, text="", font=self.font,
                                        text_color=COLORS["muted"])

    def _build_form(self):
        right = ctk.CTkFrame(self, fg_color=COLORS["panel"], corner_radius=8,
                             width=300)
        right.grid(row=1, column=1, sticky="nsew", padx=(10, 20), pady=8)
        right.grid_columnconfigure(0, weight=1)

        self.form_title = ctk.CTkLabel(right, text="Новый контакт",
                                       font=self.font_bold,
                                       text_color=COLORS["text"])
        self.form_title.grid(row=0, column=0, sticky="w", padx=16,
                             pady=(16, 10))

        ctk.CTkLabel(right, text="Имя", font=self.font_small,
                     text_color=COLORS["muted"]).grid(row=1, column=0,
                                                      sticky="w", padx=16)
        self.name_entry = ctk.CTkEntry(right, font=self.font, height=36,
                                       width=290,
                                       placeholder_text="Например, Айгерим")
        self.name_entry.grid(row=2, column=0, sticky="ew", padx=16,
                             pady=(2, 10))

        ctk.CTkLabel(right, text="Телефон", font=self.font_small,
                     text_color=COLORS["muted"]).grid(row=3, column=0,
                                                      sticky="w", padx=16)
        self.phone_entry = ctk.CTkEntry(right, font=self.font, height=36,
                                        placeholder_text="8 701 123 45 67")
        self.phone_entry.bind("<KeyRelease>", lambda _: self.check_phone())
        self.phone_entry.grid(row=4, column=0, sticky="ew", padx=16,
                              pady=(2, 2))
        self.phone_hint = ctk.CTkLabel(right, text=" ", font=self.font_small,
                                       text_color=COLORS["muted"],
                                       anchor="w")
        self.phone_hint.grid(row=5, column=0, sticky="ew", padx=16,
                             pady=(0, 14))

        self.add_button = ctk.CTkButton(
            right, text="Добавить", font=self.font_bold, height=38,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=self.on_add)
        self.add_button.grid(row=6, column=0, sticky="ew", padx=16, pady=4)

        self.save_button = ctk.CTkButton(
            right, text="Сохранить изменения", font=self.font, height=38,
            fg_color=COLORS["accent"], hover_color=COLORS["accent_hover"],
            command=self.on_update)
        self.save_button.grid(row=7, column=0, sticky="ew", padx=16, pady=4)

        self.delete_button = ctk.CTkButton(
            right, text="Удалить", font=self.font, height=38,
            fg_color=COLORS["danger"], hover_color=COLORS["danger_hover"],
            command=self.on_delete)
        self.delete_button.grid(row=8, column=0, sticky="ew", padx=16, pady=4)

        ctk.CTkButton(
            right, text="Очистить форму", font=self.font, height=34,
            fg_color="transparent", border_width=1,
            border_color=COLORS["muted"], text_color=COLORS["text"],
            hover_color=COLORS["row_alt"],
            command=self.clear_form).grid(row=9, column=0, sticky="ew",
                                          padx=16, pady=(12, 16))
        self.update_buttons()

    def _build_status(self):
        self.status = ctk.CTkLabel(self, text="", font=self.font_small,
                                   anchor="w", text_color=COLORS["muted"])
        self.status.grid(row=2, column=0, columnspan=2, sticky="ew",
                         padx=22, pady=(0, 10))

    def _style_table(self):
        """Оформление ttk.Treeview под текущую тему."""
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Contacts.Treeview",
                        background=pick("panel"),
                        fieldbackground=pick("panel"),
                        foreground=pick("text"),
                        rowheight=32, borderwidth=0,
                        font=(FONT_FAMILY, 12))
        style.configure("Contacts.Treeview.Heading",
                        background=pick("bg"), foreground=pick("muted"),
                        relief="flat", borderwidth=0,
                        font=(FONT_FAMILY, 11, "bold"), padding=(6, 6))
        style.map("Contacts.Treeview.Heading",
                  background=[("active", pick("bg"))])
        style.map("Contacts.Treeview",
                  background=[("selected", pick("select"))],
                  foreground=[("selected", pick("text"))])
        style.layout("Contacts.Treeview",
                     [("Treeview.treearea", {"sticky": "nswe"})])
        self.tree.tag_configure("alt", background=pick("row_alt"))

    def _bind_keys(self):
        self.name_entry.bind("<Return>", lambda _: self.submit())
        self.phone_entry.bind("<Return>", lambda _: self.submit())
        self.tree.bind("<Delete>", lambda _: self.on_delete())
        self.bind("<Escape>", lambda _: self.clear_form())

    # ---------- вспомогательные методы ----------

    def set_status(self, text, error=False):
        self.status.configure(text=text, text_color=COLORS["danger"]
                              if error else COLORS["muted"])

    def update_buttons(self):
        """«Добавить» активна всегда (добавляет НОВЫЙ контакт из полей
        формы), «Сохранить» и «Удалить» — только для выбранного."""
        pairs = ((self.add_button, True, "accent"),
                 (self.save_button, bool(self.selected), "accent"),
                 (self.delete_button, bool(self.selected), "danger"))
        for button, enabled, color in pairs:
            button.configure(
                state="normal" if enabled else "disabled",
                fg_color=COLORS[color] if enabled else COLORS["disabled"],
                text_color_disabled=COLORS["muted"])
        self.form_title.configure(
            text=f"Выбран: {self.selected}" if self.selected
            else "Новый контакт")

    def refresh_table(self, select=None):
        """Перерисовывает таблицу с учётом строки поиска."""
        query = self.search_entry.get().strip()
        if query:
            pairs = search_contacts(self.contacts, query)
        else:
            pairs = sorted(self.contacts.items(),
                           key=lambda pair: pair[0].casefold())

        self.tree.delete(*self.tree.get_children())
        for index, (name, phone) in enumerate(pairs):
            tags = ("alt",) if index % 2 else ()
            self.tree.insert("", "end", iid=name,
                             values=(name, format_phone(phone)), tags=tags)

        if pairs:
            self.empty_label.place_forget()
        else:
            self.empty_label.configure(
                text="Ничего не найдено" if query else "Справочник пуст")
            self.empty_label.place(relx=0.5, rely=0.5, anchor="center")

        total = len(self.contacts)
        shown = f"показано {len(pairs)} из {total}" if query else ""
        self.count_label.configure(text=f"всего {total}  {shown}".strip())

        if select and self.tree.exists(select):
            self.tree.selection_set(select)
            self.tree.see(select)

    def check_phone(self):
        """Живая подсказка под полем телефона."""
        value = self.phone_entry.get().strip()
        if not value:
            self.phone_hint.configure(text=" ")
            return
        try:
            phone = normalize_phone(value)
            self.phone_hint.configure(text=f"Будет сохранён как "
                                      f"{format_phone(phone)}",
                                      text_color=COLORS["ok"])
        except ValueError:
            self.phone_hint.configure(text="Формат: +7XXXXXXXXXX "
                                      "или 8XXXXXXXXXX",
                                      text_color=COLORS["danger"])

    def fill_form(self, name="", phone=""):
        set_entry(self.name_entry, name)
        set_entry(self.phone_entry, phone)
        self.check_phone()

    def clear_form(self):
        self.selected = None
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())
        self.fill_form()
        self.update_buttons()
        self.name_entry.focus_set()

    def persist(self, message, select=None):
        """Сохраняет файл, обновляет таблицу и статус."""
        save_contacts(self.contacts)
        self.refresh_table(select=select)
        self.set_status(message)

    # ---------- обработчики событий ----------

    def change_theme(self, value):
        ctk.set_appearance_mode("dark" if value == "Тёмная" else "light")
        self._style_table()
        self.refresh_table(select=self.selected)

    def on_select(self, _event=None):
        selection = self.tree.selection()
        if not selection:
            return
        name = selection[0]
        self.selected = name
        self.fill_form(name, format_phone(self.contacts[name]))
        self.update_buttons()

    def on_tree_click(self, event):
        """Клик по пустому месту таблицы снимает выбор."""
        if not self.tree.identify_row(event.y):
            self.clear_form()

    def submit(self):
        if self.selected:
            self.on_update()
        else:
            self.on_add()

    def on_add(self):
        try:
            name, phone = add_contact(self.contacts, self.name_entry.get(),
                                      self.phone_entry.get())
        except (ValueError, ContactError) as error:
            self.set_status(f"Ошибка: {error}", True)
            return
        set_entry(self.search_entry, "")
        self.persist(f"Добавлен: {name} {format_phone(phone)}")
        self.clear_form()

    def on_update(self):
        if not self.selected:
            self.set_status("Сначала выберите контакт в таблице", True)
            return
        try:
            name, phone = update_contact(self.contacts, self.selected,
                                         new_phone=self.phone_entry.get(),
                                         new_name=self.name_entry.get())
        except (ValueError, ContactError) as error:
            self.set_status(f"Ошибка: {error}", True)
            return
        self.selected = name
        self.persist(f"Сохранено: {name} {format_phone(phone)}", select=name)
        self.update_buttons()

    def on_delete(self):
        if not self.selected:
            return
        name = self.selected
        if not messagebox.askyesno("Удаление",
                                   f"Удалить контакт «{name}»?"):
            return
        delete_contact(self.contacts, name)
        self.clear_form()
        self.persist(f"Удалён: {name}")


if __name__ == "__main__":
    ContactsApp().mainloop()

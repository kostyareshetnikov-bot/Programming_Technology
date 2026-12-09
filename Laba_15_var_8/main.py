"""Вариант 8. Мини-справочник контактов.

Консольное приложение хранит контакты (имя, телефон) в JSON-файле.
Операции: добавление, поиск, изменение, удаление.
Дополнительно: проверка и нормализация формата телефона.

Справочник хранится как словарь {имя: телефон}: имя уникально,
поиск по точному имени и проверка повтора выполняются за O(1).
"""

import json
import re
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent / "sample_data.json"
NAME_MAX_LENGTH = 50
# Казахстанский/российский формат: +7XXXXXXXXXX или 8XXXXXXXXXX
PHONE_PATTERN = re.compile(r"^(?:\+7|8)(\d{10})$")


class ContactError(Exception):
    """Ошибка работы со справочником (нет записи, повтор имени)."""


def normalize_name(name):
    """Убирает лишние пробелы и проверяет имя."""
    name = " ".join(str(name).split())
    if not name:
        raise ValueError("Имя не может быть пустым")
    if len(name) > NAME_MAX_LENGTH:
        raise ValueError(f"Имя длиннее {NAME_MAX_LENGTH} символов")
    if not any(char.isalpha() for char in name):
        raise ValueError("Имя должно содержать хотя бы одну букву")
    return name


def normalize_phone(phone):
    """Проверяет телефон и приводит его к виду +7XXXXXXXXXX.

    Разрешены пробелы, дефисы и скобки: «8 (701) 123-45-67».
    """
    cleaned = re.sub(r"[\s\-()]", "", str(phone))
    match = PHONE_PATTERN.match(cleaned)
    if not match:
        raise ValueError(
            "Телефон должен быть в формате +7XXXXXXXXXX или 8XXXXXXXXXX"
        )
    return "+7" + match.group(1)


def format_phone(phone):
    """+77011234567 -> +7 (701) 123-45-67"""
    d = phone[2:]
    return f"+7 ({d[:3]}) {d[3:6]}-{d[6:8]}-{d[8:]}"


def find_key(contacts, name):
    """Ищет имя без учёта регистра. Возвращает ключ словаря или None."""
    target = normalize_name(name).casefold()
    for key in contacts:
        if key.casefold() == target:
            return key
    return None


def add_contact(contacts, name, phone):
    """Добавляет контакт. Повтор имени (без учёта регистра) — ошибка."""
    name = normalize_name(name)
    phone = normalize_phone(phone)
    if find_key(contacts, name) is not None:
        raise ContactError(f"Контакт «{name}» уже существует")
    contacts[name] = phone
    return name, phone


def search_contacts(contacts, query):
    """Ищет по части имени или по цифрам телефона.

    Возвращает список пар (имя, телефон), отсортированный по имени.
    """
    query = str(query).strip()
    if not query:
        raise ValueError("Пустой поисковый запрос")
    text = query.casefold()
    digits = re.sub(r"\D", "", query)

    found = []
    for name, phone in contacts.items():
        if text in name.casefold() or (len(digits) >= 3 and digits in phone):
            found.append((name, phone))
    return sorted(found, key=lambda pair: pair[0].casefold())


def update_contact(contacts, name, new_phone=None, new_name=None):
    """Изменяет телефон и/или имя существующего контакта."""
    key = find_key(contacts, name)
    if key is None:
        raise ContactError(f"Контакт «{name}» не найден")

    phone = normalize_phone(new_phone) if new_phone else contacts[key]
    final_name = key
    if new_name:
        final_name = normalize_name(new_name)
        other = find_key(contacts, final_name)
        if other is not None and other != key:
            raise ContactError(f"Имя «{final_name}» уже занято")

    del contacts[key]
    contacts[final_name] = phone
    return final_name, phone


def delete_contact(contacts, name):
    """Удаляет контакт и возвращает его телефон."""
    key = find_key(contacts, name)
    if key is None:
        raise ContactError(f"Контакт «{name}» не найден")
    return contacts.pop(key)


def load_contacts(path=DATA_FILE):
    """Загружает справочник из JSON. Если файла нет — пустой словарь."""
    path = Path(path)
    if not path.exists():
        return {}
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(f"Файл {path.name} повреждён: {error}") from error
    if not isinstance(data, list):
        raise ValueError("В файле должен храниться список контактов")

    contacts = {}
    for number, item in enumerate(data, start=1):
        try:
            add_contact(contacts, item["name"], item["phone"])
        except (KeyError, TypeError, ValueError, ContactError) as error:
            raise ValueError(f"Ошибка в записи №{number}: {error}") from error
    return contacts


def save_contacts(contacts, path=DATA_FILE):
    """Сохраняет справочник списком словарей, отсортированным по имени."""
    data = [{"name": name, "phone": phone}
            for name, phone in sorted(contacts.items(),
                                      key=lambda pair: pair[0].casefold())]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def print_contacts(pairs):
    """Выводит список пар (имя, телефон) таблицей."""
    if not pairs:
        print("Ничего не найдено.")
        return
    for number, (name, phone) in enumerate(pairs, start=1):
        print(f"{number:>3}. {name:<25} {format_phone(phone)}")


def print_menu():
    print("\n=== Справочник контактов ===")
    print("1. Все контакты")
    print("2. Добавить")
    print("3. Найти")
    print("4. Изменить")
    print("5. Удалить")
    print("0. Выход")


def handle_choice(contacts, choice):
    """Выполняет пункт меню. Возвращает True, если данные изменились."""
    if choice == "1":
        print_contacts(sorted(contacts.items(),
                              key=lambda pair: pair[0].casefold()))
        print(f"Всего контактов: {len(contacts)}")
        return False
    if choice == "2":
        name, phone = add_contact(contacts, input("Имя: "),
                                  input("Телефон: "))
        print(f"Добавлен: {name} {format_phone(phone)}")
        return True
    if choice == "3":
        print_contacts(search_contacts(contacts,
                                       input("Часть имени или номера: ")))
        return False
    if choice == "4":
        name = input("Имя контакта: ")
        if find_key(contacts, name) is None:
            raise ContactError(f"Контакт «{name}» не найден")
        new_name = input("Новое имя (Enter — не менять): ").strip()
        new_phone = input("Новый телефон (Enter — не менять): ").strip()
        if not new_name and not new_phone:
            print("Изменений нет.")
            return False
        name, phone = update_contact(contacts, name, new_phone, new_name)
        print(f"Сохранено: {name} {format_phone(phone)}")
        return True
    if choice == "5":
        name = input("Имя контакта: ")
        if find_key(contacts, name) is None:
            raise ContactError(f"Контакт «{name}» не найден")
        if input("Удалить? (да/нет): ").strip().lower() != "да":
            print("Удаление отменено.")
            return False
        delete_contact(contacts, name)
        print("Контакт удалён.")
        return True
    print("Неизвестный пункт меню, повторите ввод.")
    return False


def main():
    try:
        contacts = load_contacts()
    except ValueError as error:
        print("Ошибка загрузки:", error)
        print("Работа продолжится с пустым справочником.")
        contacts = {}

    while True:
        print_menu()
        choice = input("Выберите пункт: ").strip()
        if choice == "0":
            print("До свидания!")
            break
        try:
            if handle_choice(contacts, choice):
                save_contacts(contacts)
        except (ValueError, ContactError) as error:
            print("Ошибка:", error)


if __name__ == "__main__":
    main()

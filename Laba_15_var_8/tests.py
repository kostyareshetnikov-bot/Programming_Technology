"""Тесты для варианта 8. Запуск: python -m unittest tests.py -v"""

import json
import os
import tempfile
import unittest

from main import (ContactError, add_contact, delete_contact, format_phone,
                  load_contacts, normalize_phone, save_contacts,
                  search_contacts, update_contact)


class TestRequiredScenarios(unittest.TestCase):

    def test_empty_directory(self):
        """Граничный случай: пустой справочник."""
        contacts = {}
        self.assertEqual(search_contacts(contacts, "Айгерим"), [])
        with self.assertRaises(ContactError):
            delete_contact(contacts, "Айгерим")

    def test_one_record(self):
        """Обычный случай: одна запись — добавление и поиск."""
        contacts = {}
        add_contact(contacts, "Айгерим", "8 (701) 111-22-33")
        self.assertEqual(contacts, {"Айгерим": "+77011112233"})
        self.assertEqual(search_contacts(contacts, "айг"),
                         [("Айгерим", "+77011112233")])

    def test_duplicate_name(self):
        """Ошибочный случай: повтор имени (в том числе в другом регистре)."""
        contacts = {}
        add_contact(contacts, "Данияр", "+77020000000")
        with self.assertRaises(ContactError):
            add_contact(contacts, "данияр", "+77021111111")
        self.assertEqual(len(contacts), 1)


class TestPhone(unittest.TestCase):

    def test_formats(self):
        self.assertEqual(normalize_phone("+7 701 123 45 67"), "+77011234567")
        self.assertEqual(normalize_phone("87011234567"), "+77011234567")

    def test_bad_phones(self):
        bad = ("12345", "+7701123456", "+1 701 123 45 67", "8701abc4567")
        for phone in bad:
            with self.subTest(phone=phone):
                with self.assertRaises(ValueError):
                    normalize_phone(phone)

    def test_pretty_format(self):
        self.assertEqual(format_phone("+77011234567"), "+7 (701) 123-45-67")


class TestEditing(unittest.TestCase):

    def setUp(self):
        self.contacts = {}
        add_contact(self.contacts, "Арман", "+77010000001")
        add_contact(self.contacts, "Мадина", "+77010000002")

    def test_update_phone(self):
        update_contact(self.contacts, "арман", new_phone="87779998877")
        self.assertEqual(self.contacts["Арман"], "+77779998877")

    def test_rename(self):
        update_contact(self.contacts, "Арман", new_name="Арман К.")
        self.assertIn("Арман К.", self.contacts)
        self.assertNotIn("Арман", self.contacts)

    def test_rename_to_existing(self):
        with self.assertRaises(ContactError):
            update_contact(self.contacts, "Арман", new_name="МАДИНА")

    def test_update_missing(self):
        with self.assertRaises(ContactError):
            update_contact(self.contacts, "Ерлан", new_phone="87010000003")

    def test_delete(self):
        self.assertEqual(delete_contact(self.contacts, "Мадина"),
                         "+77010000002")
        self.assertEqual(len(self.contacts), 1)

    def test_search_by_digits(self):
        self.assertEqual(search_contacts(self.contacts, "0002"),
                         [("Мадина", "+77010000002")])

    def test_empty_query(self):
        with self.assertRaises(ValueError):
            search_contacts(self.contacts, "  ")

    def test_empty_name(self):
        with self.assertRaises(ValueError):
            add_contact(self.contacts, "   ", "87010000009")


class TestFile(unittest.TestCase):

    def setUp(self):
        fd, self.path = tempfile.mkstemp(suffix=".json")
        os.close(fd)

    def tearDown(self):
        os.remove(self.path)

    def test_save_and_load(self):
        contacts = {}
        add_contact(contacts, "Тимур", "87051234567")
        save_contacts(contacts, self.path)
        self.assertEqual(load_contacts(self.path), contacts)

    def test_duplicate_in_file(self):
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump([{"name": "Асель", "phone": "87010000001"},
                       {"name": "асель", "phone": "87010000002"}], file)
        with self.assertRaises(ValueError):
            load_contacts(self.path)

    def test_broken_file(self):
        with open(self.path, "w", encoding="utf-8") as file:
            file.write("{not json")
        with self.assertRaises(ValueError):
            load_contacts(self.path)


if __name__ == "__main__":
    unittest.main(verbosity=2)

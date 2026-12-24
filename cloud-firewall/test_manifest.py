"""Tests of manifest.py: python3 -m unittest discover cloud-firewall"""

import json
import tempfile
import unittest
from pathlib import Path

import manifest
from files import Refused, parse_json
from test_lists import example

EMPTY = {"schema": 1, "serial": 4, "cache_hours": 24, "clouds": {}}


class Manifest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        (self.folder / "lists").mkdir()
        self.save_manifest(EMPTY)

    def save_manifest(self, content: dict) -> None:
        (self.folder / "manifest.json").write_text(json.dumps(content))

    def save_list(self, **changes: object) -> None:
        (self.folder / "lists" / "example.json").write_text(json.dumps(example(**changes)))

    def written(self, published: dict) -> dict:
        manifest.write_manifest(self.folder, published)
        return manifest.read_manifest(self.folder)

    def refused(self, why: str, published: dict) -> None:
        with self.assertRaisesRegex(Refused, why):
            manifest.check_manifest(self.folder, published)

    def test_a_new_list_gets_into_the_manifest_and_raises_the_serial_once(self) -> None:
        self.save_list()
        self.refused("does not match the lists", EMPTY)
        self.written(EMPTY)
        content = self.written(EMPTY)
        manifest.check_manifest(self.folder, EMPTY)
        self.assertEqual(content["serial"], 5)
        self.assertEqual(content["clouds"]["example"]["source"], "tevura")

    def test_nothing_changed_keeps_the_serial(self) -> None:
        self.assertEqual(self.written(EMPTY), EMPTY)

    def test_an_entry_edited_by_hand_needs_a_higher_serial(self) -> None:
        cloud = {
            "label": "Example",
            "source": "account",
            "hosts": {"default": "{account}.example.com"},
            "ports": [{"protocol": "tcp", "ports": "443"}],
        }
        self.save_manifest(EMPTY | {"clouds": {"example": cloud}})
        self.refused("under the same serial", EMPTY)
        self.written(EMPTY)
        manifest.check_manifest(self.folder, EMPTY)

    def test_a_changed_list_needs_a_higher_version(self) -> None:
        self.save_list()
        published = self.written(EMPTY)
        self.save_list(ipv4=["1.0.0.0/24"])
        self.written(published)
        self.refused("raise its version above 1", published)
        self.save_list(ipv4=["1.0.0.0/24"], version=2)
        self.written(published)
        manifest.check_manifest(self.folder, published)

    def test_a_file_that_is_not_a_list_is_refused(self) -> None:
        (self.folder / "lists" / "notes.txt").write_text("x")
        self.refused("not a list", EMPTY)

    def test_a_repeated_key_is_refused(self) -> None:
        with self.assertRaisesRegex(ValueError, "twice"):
            parse_json(b'{"schema": 1, "schema": 1}')


if __name__ == "__main__":
    unittest.main()

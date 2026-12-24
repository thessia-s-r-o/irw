"""Tests of manifest.py: python3 -m unittest discover cloud-firewall"""

import json
import tempfile
import unittest
from pathlib import Path

import manifest


def example(**changes: object) -> dict:
    listed = {
        "schema": 1,
        "id": "example",
        "version": 1,
        "label": "Example",
        "source": "https://example.com/addresses",
        "checked": "2026-12-24",
        "ports": [{"protocol": "tcp", "ports": "443"}],
        "ipv4": ["1.1.1.0/24"],
    }
    return listed | changes


class Lists(unittest.TestCase):
    def refused(self, why: str, **changes: object) -> None:
        with self.assertRaisesRegex(manifest.Refused, why):
            manifest.check_list(example(**changes), "example")

    def test_a_correct_list_passes(self) -> None:
        manifest.check_list(example(), "example")
        regions = {"eu": {"ipv4": ["1.1.1.0/24"], "ipv6": ["2606:4700::/32"]}}
        with_regions = example(regions=regions)
        del with_regions["ipv4"]
        manifest.check_list(with_regions, "example")

    def test_addresses_that_are_not_public_are_refused(self) -> None:
        for address in ("10.0.0.0/16", "127.0.0.0/24", "169.254.0.0/16", "224.0.0.0/24"):
            self.refused("not a public address", ipv4=[address])
        self.refused("not a public address", ipv6=["fd00::/32"])

    def test_a_range_that_is_too_wide_is_refused(self) -> None:
        self.refused("wider than /12", ipv4=["52.0.0.0/11"])
        self.refused("wider than /28", ipv6=["2600::/20"])

    def test_an_impossible_address_is_refused(self) -> None:
        self.refused("does not appear to be", ipv4=["284.244.11.2/32"])
        self.refused("has host bits set", ipv4=["1.1.1.1/24"])
        self.refused("other family", ipv4=["2606:4700::/32"])

    def test_an_impossible_port_is_refused(self) -> None:
        for ports in ("0-65535", "65536", "500-400", "any", 443):
            self.refused("not a port", ports=[{"protocol": "tcp", "ports": ports}])

    def test_an_unknown_key_is_refused(self) -> None:
        self.refused("unknown keys", note="x")

    def test_an_id_other_than_the_file_name_is_refused(self) -> None:
        self.refused("file name", id="other")


class Manifest(unittest.TestCase):
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        (self.folder / "lists").mkdir()
        empty = {"schema": 1, "serial": 1, "clouds": {}}
        (self.folder / "manifest.json").write_text(json.dumps(empty))

    def save(self, **changes: object) -> None:
        (self.folder / "lists" / "example.json").write_text(json.dumps(example(**changes)))

    def test_a_new_list_gets_into_the_manifest_and_raises_the_serial(self) -> None:
        self.save()
        with self.assertRaisesRegex(manifest.Refused, "does not match"):
            manifest.check_manifest(self.folder)
        manifest.write_manifest(self.folder)
        manifest.check_manifest(self.folder)
        written = manifest.read_manifest(self.folder)
        self.assertEqual(written["serial"], 2)
        self.assertEqual(written["clouds"]["example"]["file"], "lists/example.json")

    def test_a_changed_list_needs_a_higher_version(self) -> None:
        self.save()
        manifest.write_manifest(self.folder)
        self.save(ipv4=["1.0.0.0/24"])
        with self.assertRaisesRegex(manifest.Refused, "raise its version"):
            manifest.write_manifest(self.folder)
        self.save(ipv4=["1.0.0.0/24"], version=2)
        manifest.write_manifest(self.folder)
        manifest.check_manifest(self.folder)

    def test_a_repeated_key_is_refused(self) -> None:
        (self.folder / "manifest.json").write_text('{"schema": 1, "schema": 1}')
        with self.assertRaisesRegex(manifest.Refused, "twice"):
            manifest.read_manifest(self.folder)


if __name__ == "__main__":
    unittest.main()

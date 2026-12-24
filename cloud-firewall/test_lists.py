"""Tests of lists.py: python3 -m unittest discover cloud-firewall"""

import unittest

from files import Refused
from lists import check_list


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
        with self.assertRaisesRegex(Refused, why):
            check_list(example(**changes), "example")

    def test_a_correct_list_passes(self) -> None:
        check_list(example(), "example")
        regions = {"eu": {"ipv4": ["1.1.1.0/24"], "ipv6": ["2606:4700::/32"]}}
        with_regions = example(regions=regions)
        del with_regions["ipv4"]
        check_list(with_regions, "example")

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

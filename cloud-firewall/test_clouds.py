"""Tests of clouds.py: python3 -m unittest discover cloud-firewall"""

import json
import unittest
from pathlib import Path

from clouds import check_cloud
from files import Refused

PUBLISHED = json.loads((Path(__file__).parent / "manifest.json").read_text())["clouds"]


class Clouds(unittest.TestCase):
    def refused(self, why: str, name: str, **changes: object) -> None:
        with self.assertRaisesRegex(Refused, why):
            check_cloud(name, PUBLISHED[name] | changes)

    def test_an_address_that_is_not_plain_https_is_refused(self) -> None:
        for url in (
            "http://ip-ranges.amazonaws.com/ip-ranges.json",
            "https://user@ip-ranges.amazonaws.com/ip-ranges.json",
            "https://ip-ranges.amazonaws.com:8443/ip-ranges.json",
            "https://ip-ranges.amazonaws.com/ip-ranges.json?a=1",
            "https://ip-ranges.amazonaws.com",
            None,
        ):
            self.refused("not a plain https address", "aws-s3", url=url)

    def test_a_whole_cloud_is_refused(self) -> None:
        for service in ("AMAZON", "EC2", ""):
            self.refused("one service of Amazon", "aws-s3", select={"service": service})

    def test_rows_of_microsoft_365_have_to_be_named(self) -> None:
        for rows in ([], ["1"], None):
            self.refused("ids of rows", "microsoft-365-exchange", select={"rows": rows})

    def test_an_authority_has_to_be_known(self) -> None:
        for issuers in ([], ["nobody"], "amazon"):
            self.refused("not authorities", "aws-s3", issuers=issuers)

    def test_a_cache_that_never_or_always_expires_is_refused(self) -> None:
        for ttl in ("0m", "4m", "169h", "1.5h", "24", "24H", "1h30m", " 1h", "1h\n", 24, None):
            self.refused("ttl", "aws-s3", ttl=ttl)

    def test_the_shortest_and_the_longest_cache_pass(self) -> None:
        for ttl in ("5m", "30m", "1h", "168h", "10080m"):
            check_cloud("aws-s3", PUBLISHED["aws-s3"] | {"ttl": ttl})

    def test_a_host_without_the_account_is_refused(self) -> None:
        for host in ("r2.cloudflarestorage.com", "{account}.com", "x.{account}.example.com"):
            self.refused("hosts", "cloudflare-r2", hosts={"default": host})
        self.refused("no default", "cloudflare-r2", hosts={})

    def test_a_hash_of_an_official_list_is_refused(self) -> None:
        self.refused("exactly the keys", "aws-s3", sha256="00")

    def test_an_unknown_source_is_refused(self) -> None:
        self.refused("source is not", "aws-s3", source="other")

    def test_our_list_is_never_at_another_address(self) -> None:
        cloud = {
            "label": "Example",
            "source": "tevura",
            "format": "tevura-list",
            "url": "https://example.com/example.json",
            "version": 1,
            "sha256": "00",
        }
        with self.assertRaisesRegex(Refused, "address of our own list"):
            check_cloud("example", cloud)


if __name__ == "__main__":
    unittest.main()

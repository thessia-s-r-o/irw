"""The lists we maintain ourselves: lists/<id>.json, as the README describes them."""

import re
from datetime import date
from ipaddress import ip_network
from pathlib import Path

from files import Refused, is_count, read_json

SCHEMA = 1
LIST_BYTES_MAX = 1024 * 1024
# A shorter prefix covers so many addresses that the rule would hardly limit anything.
SHORTEST_PREFIX = {"ipv4": 12, "ipv6": 28}
LIST_KEYS = {"schema", "id", "version", "label", "source", "checked", "ports"}


def read_list(path: Path) -> dict:
    """The list in `path`, refused unless every part of it is as the README says."""
    if path.stat().st_size > LIST_BYTES_MAX:
        raise Refused(f"{path.name}: larger than {LIST_BYTES_MAX} bytes")
    listed = read_json(path)
    try:
        check_list(listed, path.stem)
    except Refused as why:
        raise Refused(f"{path.name}: {why}") from None
    return listed


def check_list(listed: dict, name: str) -> None:
    has_regions = "regions" in listed
    address_keys = {"regions"} if has_regions else set(listed) & {"ipv4", "ipv6"}
    if set(listed) != LIST_KEYS | address_keys or not address_keys:
        raise Refused("missing or unknown keys")
    if listed["schema"] != SCHEMA or listed["id"] != name:
        raise Refused("wrong schema, or an id other than the file name")
    if not is_count(listed["version"]):
        raise Refused("version is not a whole number from 1")
    if not isinstance(listed["label"], str) or not listed["label"].strip():
        raise Refused("no label")
    if not isinstance(listed["source"], str) or not listed["source"].startswith("https://"):
        raise Refused("source is not an https address")
    check_date(listed["checked"])
    check_ports(listed["ports"])
    if has_regions:
        check_regions(listed["regions"])
    else:
        check_addresses({key: listed[key] for key in address_keys})


def check_date(value: object) -> None:
    try:
        date.fromisoformat(value)
    except (TypeError, ValueError):
        raise Refused(f"checked is not a date: {value!r}") from None


def check_ports(entries: object) -> None:
    if not isinstance(entries, list) or not entries:
        raise Refused("no ports")
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != {"protocol", "ports"}:
            raise Refused(f"ports: unknown shape: {entry!r}")
        if entry["protocol"] not in ("tcp", "udp"):
            raise Refused(f"ports: unknown protocol: {entry['protocol']!r}")
        if not is_port_range(entry["ports"]):
            raise Refused(f"ports: not a port or a range: {entry['ports']!r}")


def is_port_range(value: object) -> bool:
    if not isinstance(value, str) or not re.fullmatch(r"[1-9][0-9]*(-[1-9][0-9]*)?", value):
        return False
    first, _, last = value.partition("-")
    return int(first) <= int(last or first) <= 65535


def check_regions(regions: object) -> None:
    if not isinstance(regions, dict) or not regions:
        raise Refused("no regions")
    for region, addresses in regions.items():
        if not region or not isinstance(addresses, dict):
            raise Refused(f"region {region!r}: unknown shape")
        check_addresses(addresses)


def check_addresses(addresses: dict) -> None:
    if not addresses or not set(addresses) <= {"ipv4", "ipv6"}:
        raise Refused("addresses: only ipv4 and ipv6 are known")
    for family, ranges in addresses.items():
        if not isinstance(ranges, list) or not ranges:
            raise Refused(f"{family}: no addresses")
        if len(set(map(str, ranges))) != len(ranges):
            raise Refused(f"{family}: an address is there twice")
        for text in ranges:
            check_range(text, family)


def check_range(text: object, family: str) -> None:
    if not isinstance(text, str) or "/" not in text:
        raise Refused(f"{family}: not a range such as 203.0.113.0/24: {text!r}")
    try:
        network = ip_network(text)
    except ValueError as why:
        raise Refused(f"{family}: {why}") from None
    if f"ipv{network.version}" != family:
        raise Refused(f"{family}: an address of the other family: {text}")
    if network.prefixlen < SHORTEST_PREFIX[family]:
        raise Refused(f"{family}: wider than /{SHORTEST_PREFIX[family]}: {text}")
    if not network.is_global or network.is_multicast:
        raise Refused(f"{family}: not a public address: {text}")

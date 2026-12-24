#!/usr/bin/env python3
"""Check the lists in this folder and keep manifest.json in step with them.

    python3 manifest.py check    fail when a list is wrong or the manifest is out of date
    python3 manifest.py write    check the lists, then write manifest.json
"""

import hashlib
import json
import re
import sys
from datetime import date
from ipaddress import ip_network
from pathlib import Path

FOLDER = Path(__file__).resolve().parent
SCHEMA = 1
LIST_BYTES_MAX = 1024 * 1024
# A shorter prefix covers so many addresses that the rule would hardly limit anything.
SHORTEST_PREFIX = {"ipv4": 12, "ipv6": 28}
LIST_KEYS = {"schema", "id", "version", "label", "source", "checked", "ports"}


class Refused(Exception):
    """A file that must not be published, with the reason for people."""


def main(arguments: list[str]) -> int:
    if arguments not in (["check"], ["write"]):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        if arguments == ["check"]:
            check_manifest(FOLDER)
        else:
            write_manifest(FOLDER)
    except Refused as why:
        print(f"refused: {why}", file=sys.stderr)
        return 1
    return 0


def check_manifest(folder: Path) -> None:
    clouds = clouds_of(folder)
    if read_manifest(folder)["clouds"] != clouds:
        raise Refused("manifest.json does not match the lists, run: manifest.py write")
    print(f"{len(clouds)} lists, manifest.json matches")


def write_manifest(folder: Path) -> None:
    clouds = clouds_of(folder)
    manifest = read_manifest(folder)
    if manifest["clouds"] == clouds:
        print("manifest.json is up to date")
        return
    for name, cloud in clouds.items():
        refuse_unraised_version(name, manifest["clouds"].get(name), cloud)
    manifest["serial"] += 1
    manifest["clouds"] = clouds
    text = json.dumps(manifest, indent=2) + "\n"
    (folder / "manifest.json").write_bytes(text.encode())
    print(f"manifest.json written, serial {manifest['serial']}")


def refuse_unraised_version(name: str, before: dict | None, now: dict) -> None:
    changed = before is not None and before["sha256"] != now["sha256"]
    if changed and now["version"] <= before["version"]:
        raise Refused(f"{name}: the list changed, raise its version above {before['version']}")


def read_manifest(folder: Path) -> dict:
    manifest = read_json(folder / "manifest.json")
    if set(manifest) != {"schema", "serial", "clouds"} or manifest["schema"] != SCHEMA:
        raise Refused("manifest.json: unknown shape")
    if not is_count(manifest["serial"]) or not isinstance(manifest["clouds"], dict):
        raise Refused("manifest.json: unknown shape")
    return manifest


def clouds_of(folder: Path) -> dict:
    """What the manifest has to say about the lists in the folder."""
    clouds = {}
    for path in sorted((folder / "lists").glob("*")):
        if path.name == ".gitkeep":
            continue
        listed = read_list(path)
        clouds[listed["id"]] = {
            "file": f"lists/{path.name}",
            "version": listed["version"],
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    return clouds


def read_list(path: Path) -> dict:
    """The list in `path`, refused unless every part of it is as the README says."""
    if path.suffix != ".json" or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", path.stem):
        raise Refused(f"{path.name}: not a name of a list")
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


def is_count(value: object) -> bool:
    return type(value) is int and value >= 1


def read_json(path: Path) -> dict:
    try:
        content = json.loads(path.read_bytes(), object_pairs_hook=without_repeated_keys)
    except (OSError, ValueError) as why:
        raise Refused(f"{path.name}: {why}") from None
    if not isinstance(content, dict):
        raise Refused(f"{path.name}: not a JSON object")
    return content


def without_repeated_keys(pairs: list) -> dict:
    """JSON lets a key repeat and the last one wins, which could hide a change in review."""
    content = dict(pairs)
    if len(content) != len(pairs):
        raise ValueError("a key is there twice")
    return content


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

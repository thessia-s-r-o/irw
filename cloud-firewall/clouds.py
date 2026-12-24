"""The entries of manifest.json: one cloud service each, with where its addresses come from."""

import re
from urllib.parse import urlsplit

from files import Refused, is_count
from lists import check_ports

ID = re.compile(r"[a-z0-9]+(-[a-z0-9]+)*")
LISTS_URL = "https://raw.githubusercontent.com/thessia-s-r-o/tevura/main/cloud-firewall/lists/"
# What Tevura calls the public certificate authorities it knows by their keys.
ISSUERS = {
    "actalis", "amazon", "certum", "digicert", "globalsign", "godaddy", "google", "harica",
    "identrust", "letsencrypt", "microsoft", "sectigo", "sslcom",
}  # fmt: skip
CACHE_HOURS_MAX = 7 * 24
HOST = re.compile(r"\{account\}(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?){2,}")


def check_cloud(name: str, cloud: object) -> None:
    if not ID.fullmatch(name):
        raise Refused(f"{name!r}: not an id of a cloud")
    if not isinstance(cloud, dict):
        raise Refused(f"{name}: unknown shape")
    check = {"external": check_external, "account": check_account, "tevura": check_tevura}.get(
        cloud.get("source")
    )
    try:
        if check is None:
            raise Refused("source is not external, account or tevura")
        if not isinstance(cloud.get("label"), str) or not cloud["label"].strip():
            raise Refused("no label")
        check(name, cloud)
    except Refused as why:
        raise Refused(f"{name}: {why}") from None


def check_external(_: str, cloud: dict) -> None:
    """The provider's own list, read directly from the provider."""
    keys = {"label", "source", "format", "url", "issuers", "cache_hours", "select", "ports"}
    expect_keys(cloud, keys)
    check_select(cloud["format"], cloud["select"])
    check_url(cloud["url"])
    issuers = cloud["issuers"]
    if not isinstance(issuers, list) or not issuers or not set(map(str, issuers)) <= ISSUERS:
        raise Refused(f"issuers: not authorities Tevura knows: {issuers!r}")
    check_cache_hours(cloud["cache_hours"])
    check_ports(cloud["ports"])


def check_cache_hours(hours: object) -> None:
    if not is_count(hours) or hours > CACHE_HOURS_MAX:
        raise Refused(f"cache_hours: expected 1 to {CACHE_HOURS_MAX}: {hours!r}")


def check_select(form: object, select: object) -> None:
    """Which part of the provider's list belongs to the service."""
    if form == "aws-ip-ranges":
        # AMAZON and EC2 are servers anybody can rent, a rule for them would limit nothing.
        service = select.get("service") if isinstance(select, dict) else None
        if not isinstance(service, str) or len(select) != 1 or service in ("", "AMAZON", "EC2"):
            raise Refused("select: expected one service of Amazon other than AMAZON and EC2")
    elif form == "microsoft-365-endpoints":
        rows = select.get("rows") if isinstance(select, dict) else None
        if not isinstance(rows, list) or not rows or not all(map(is_count, rows)):
            raise Refused("select: expected the ids of rows")
        if len(select) != 1:
            raise Refused("select: expected the ids of rows")
    else:
        raise Refused(f"unknown format: {form!r}")


def check_url(url: object) -> None:
    parts = urlsplit(url) if isinstance(url, str) else None
    if parts is None or url != f"https://{parts.hostname}{parts.path}" or not parts.path:
        raise Refused(f"url: not a plain https address: {url!r}")


def check_account(_: str, cloud: dict) -> None:
    """No list: the service is opened by the name of the account's server."""
    expect_keys(cloud, {"label", "source", "hosts", "ports"})
    hosts = cloud["hosts"]
    if not isinstance(hosts, dict) or "default" not in hosts:
        raise Refused("hosts: no default")
    for place, host in hosts.items():
        if not ID.fullmatch(place) or not isinstance(host, str) or not HOST.fullmatch(host):
            raise Refused(f"hosts: {place!r}: not {{account}} and a domain: {host!r}")
    check_ports(cloud["ports"])


def check_tevura(name: str, cloud: dict) -> None:
    """A list we maintain. Its version and hash are held against the file by manifest.py."""
    expect_keys(cloud, {"label", "source", "format", "url", "version", "sha256"})
    if cloud["format"] != "tevura-list" or cloud["url"] != f"{LISTS_URL}{name}.json":
        raise Refused("not the format or the address of our own list")


def expect_keys(cloud: dict, keys: set[str]) -> None:
    if set(cloud) != keys:
        raise Refused(f"expected exactly the keys {', '.join(sorted(keys))}")

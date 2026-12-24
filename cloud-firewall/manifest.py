#!/usr/bin/env python3
"""Check manifest.json and the lists of this folder.

    python3 manifest.py check    fail when something is wrong or out of date
    python3 manifest.py write    enter our own lists into the manifest and raise its serial

Both compare with the published manifest, which is the one in the branch origin/main.
"""

import hashlib
import json
import subprocess
import sys
from pathlib import Path

from clouds import LISTS_URL, check_cache_hours, check_cloud
from files import Refused, is_count, parse_json, read_json
from lists import read_list

FOLDER = Path(__file__).resolve().parent
SCHEMA = 1


def main(arguments: list[str]) -> int:
    if arguments not in (["check"], ["write"]):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        published = published_manifest(FOLDER)
        if arguments == ["write"]:
            write_manifest(FOLDER, published)
        check_manifest(FOLDER, published)
    except Refused as why:
        print(f"refused: {why}", file=sys.stderr)
        return 1
    return 0


def published_manifest(folder: Path) -> dict:
    asked = ["git", "-C", str(folder), "show", "origin/main:./manifest.json"]
    answer = subprocess.run(asked, capture_output=True)
    if answer.returncode != 0:
        raise Refused(f"the published manifest: {answer.stderr.decode().strip()}")
    return parse_json(answer.stdout)


def write_manifest(folder: Path, published: dict) -> None:
    manifest = read_manifest(folder)
    others = {id: cloud for id, cloud in manifest["clouds"].items() if not is_ours(cloud)}
    ours = our_clouds(folder)
    if twice := sorted(set(others) & set(ours)):
        raise Refused(f"both a list of ours and another source: {', '.join(twice)}")
    manifest["clouds"] = dict(sorted((others | ours).items()))
    manifest["serial"] = published["serial"]
    if manifest != published:
        manifest["serial"] += 1
    text = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    (folder / "manifest.json").write_bytes(text.encode())


def check_manifest(folder: Path, published: dict) -> None:
    manifest = read_manifest(folder)
    for name, cloud in manifest["clouds"].items():
        check_cloud(name, cloud)
    listed = {id: cloud for id, cloud in manifest["clouds"].items() if is_ours(cloud)}
    ours = our_clouds(folder)
    if listed != ours:
        raise Refused("manifest.json does not match the lists, run: manifest.py write")
    for name, cloud in ours.items():
        refuse_unraised_version(name, published["clouds"].get(name, {}), cloud)
    if manifest != published and manifest["serial"] <= published["serial"]:
        raise Refused("the manifest changed under the same serial, run: manifest.py write")
    print(f"serial {manifest['serial']}, {len(manifest['clouds'])} clouds, {len(ours)} of them ours")


def refuse_unraised_version(name: str, before: dict, now: dict) -> None:
    changed = "sha256" in before and before["sha256"] != now["sha256"]
    if changed and now["version"] <= before["version"]:
        raise Refused(f"{name}: the list changed, raise its version above {before['version']}")


def read_manifest(folder: Path) -> dict:
    manifest = read_json(folder / "manifest.json")
    keys = {"schema", "serial", "cache_hours", "clouds"}
    if set(manifest) != keys or manifest["schema"] != SCHEMA:
        raise Refused("manifest.json: unknown shape")
    if not is_count(manifest["serial"]) or not isinstance(manifest["clouds"], dict):
        raise Refused("manifest.json: unknown shape")
    check_cache_hours(manifest["cache_hours"])
    return manifest


def is_ours(cloud: object) -> bool:
    return isinstance(cloud, dict) and cloud.get("source") == "tevura"


def our_clouds(folder: Path) -> dict:
    """What the manifest has to say about the lists in the folder."""
    clouds = {}
    for path in sorted((folder / "lists").iterdir()):
        if path.name == ".gitkeep":
            continue
        if path.suffix != ".json":
            raise Refused(f"lists/{path.name}: not a list")
        listed = read_list(path)
        clouds[listed["id"]] = {
            "label": listed["label"],
            "source": "tevura",
            "format": "tevura-list",
            "url": f"{LISTS_URL}{path.name}",
            "version": listed["version"],
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    return clouds


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

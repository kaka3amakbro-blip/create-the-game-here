#!/usr/bin/env python3
"""Verify pinned Quaternius Stylized Nature MegaKit Standard assets and CC0 licence."""
from __future__ import annotations

import csv
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets" / "world" / "quaternius" / "nature"
LICENSE_PATH = ROOT / "assets" / "world" / "quaternius" / "licenses" / "Stylized_Nature_MegaKit_Standard_LICENSE.txt"
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.csv"
SOURCE_COMMIT = "214dec451d66358af7be4df42ad44c9bdf0a8cb8"
SOURCE_REPOSITORY = "parrisdigital/repo-magical-kingdom"
SOURCE_URL = "https://quaternius.com/packs/stylizednaturemegakit.html"

EXPECTED = {
    "Bush_Common.glb": (58932, "71c579ea952aa6a73ba4990a64d27eb6af424875"),
    "Bush_Common_Flowers.glb": (176380, "8be82551df50a334dfa7f58976af49c4c7888e2f"),
    "CommonTree_1.glb": (285236, "194718b2ba6c2bb79002a03f4b0bb933e63c269d"),
    "CommonTree_2.glb": (269832, "39e4bb7473fa566e9bb3994b8144fb64b48c862c"),
    "CommonTree_3.glb": (235540, "d3ab504e8f4c11f4b111e1f83cc446215e1e63d7"),
    "DeadTree_1.glb": (222220, "b0b35d069bd74ab90aa22f8a800b8ca5ef52def2"),
    "Fern_1.glb": (122292, "6702575ea3eb8a5ef3b3e01f6287e729ef0c509b"),
    "Flower_3_Group.glb": (187080, "71e8eb2d6f2d6c28f349f7452b59429cdae3c301"),
    "Flower_4_Group.glb": (197940, "6fd1167960198f3bb7cb1ca15ce951bb52483e9e"),
    "Grass_Common_Short.glb": (6276, "0af5d2db2f66b71f6676b56e73b35dba04215410"),
    "Mushroom_Common.glb": (98324, "5f8abfee3ad836445a4797fbd13e9a8a0c1e2ea1"),
    "Pine_1.glb": (177952, "c15073ef4d89c0eba377d4970a4c2785a5f3e761"),
    "Pine_2.glb": (173328, "ec6279b69df2c6b0bde815b1c4360f3b567d9947"),
    "RockPath_Round_Small_1.glb": (72084, "f38c2e3f9e440ed531c425e6af087d397b0ddfa4"),
    "Rock_Medium_1.glb": (59152, "a9654da414ac1237b2e57f4e37bba09c9a1969e2"),
    "Rock_Medium_2.glb": (57964, "2b02ecd56c33c3622f4cb77c68c80444c38133cd"),
    "TwistedTree_1.glb": (346396, "767277a020f48b9eb154ff592bf91334549de911"),
    "TwistedTree_2.glb": (351892, "764bfb2a096c6aecb91305dee24f090db5c02e0f"),
}


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def read_glb_json(data: bytes, name: str) -> dict:
    if len(data) < 20 or data[:4] != b"glTF":
        raise SystemExit(f"{name}: invalid GLB header")
    version, length = struct.unpack_from("<II", data, 4)
    if version != 2 or length != len(data):
        raise SystemExit(f"{name}: invalid GLB version or total length")
    json_length, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A or 20 + json_length > len(data):
        raise SystemExit(f"{name}: missing or invalid glTF JSON chunk")
    try:
        return json.loads(data[20:20 + json_length].rstrip(b" \t\r\n\0").decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"{name}: malformed GLB JSON: {exc}") from exc


def register_manifest_rows() -> None:
    existing = set()
    with MANIFEST_PATH.open("r", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            existing.add(row["asset_id"])
    with MANIFEST_PATH.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        for filename in EXPECTED:
            asset_id = "quaternius_nature_" + filename.removesuffix(".glb").lower()
            if asset_id in existing:
                continue
            writer.writerow([
                asset_id,
                f"assets/world/quaternius/nature/{filename}",
                f"Quaternius Stylized Nature MegaKit Standard via pinned {SOURCE_REPOSITORY}@{SOURCE_COMMIT}; upstream {SOURCE_URL}",
                "CC0 1.0 Universal",
                "Imported GLB; source hash and Godot mesh import validated; MultiMesh foliage integration",
            ])


def main() -> None:
    if not LICENSE_PATH.is_file():
        raise SystemExit("Missing Quaternius Standard asset licence file.")
    licence = LICENSE_PATH.read_text(encoding="utf-8")
    for token in ("CC0 1.0 Universal", "creativecommons.org/publicdomain/zero/1.0", "Quaternius"):
        if token not in licence:
            raise SystemExit(f"Nature kit licence is missing: {token}")

    for filename, (expected_size, expected_sha) in EXPECTED.items():
        path = ASSET_DIR / filename
        if not path.is_file():
            raise SystemExit(f"Missing nature GLB: {filename}")
        data = path.read_bytes()
        if len(data) != expected_size:
            raise SystemExit(f"{filename}: byte length {len(data)} != {expected_size}")
        actual_sha = git_blob_sha1(data)
        if actual_sha != expected_sha:
            raise SystemExit(f"{filename}: Git blob SHA mismatch: {actual_sha}")
        document = read_glb_json(data, filename)
        meshes = len(document.get("meshes", []))
        if meshes < 1:
            raise SystemExit(f"{filename}: no glTF meshes were found")
        print(
            f"NATURE_ASSET_OK {filename}: bytes={len(data)} "
            f"meshes={meshes} git_blob_sha1={actual_sha}"
        )

    register_manifest_rows()
    print(f"NATURE_ASSET_LICENSE_OK: CC0 1.0; upstream commit {SOURCE_COMMIT}")
    print("NATURE_ASSET_MANIFEST_OK")
    print("NATURE_ASSET_SOURCE_VALIDATION_OK")


if __name__ == "__main__":
    main()

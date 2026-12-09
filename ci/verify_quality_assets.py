#!/usr/bin/env python3
"""Verify pinned, licensed, real GLB character and animation inputs."""
from __future__ import annotations

import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets" / "vendor" / "quaternius"

EXPECTED = {
    "night-striker.glb": {
        "size": 6_465_208,
        "git_blob_sha1": "14697e33502e41ddbc1b7fdbf56bbf0478027700",
        "requires_skin": True,
        "requires_mesh": True,
        "requires_animations": False,
    },
    "universal-animation-library.glb": {
        "size": 2_714_756,
        "git_blob_sha1": "4fccf561b9b2ef73f611efe21981ef8739080065",
        "requires_skin": True,
        "requires_mesh": False,
        "requires_animations": True,
    },
}


def git_blob_sha1(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def read_glb_json(data: bytes, name: str) -> dict:
    if len(data) < 20 or data[:4] != b"glTF":
        raise SystemExit(f"{name}: missing GLB magic header")
    version, declared_length = struct.unpack_from("<II", data, 4)
    if version != 2:
        raise SystemExit(f"{name}: expected glTF 2.0, got version {version}")
    if declared_length != len(data):
        raise SystemExit(
            f"{name}: GLB length mismatch ({declared_length} != {len(data)})"
        )
    json_length, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A:
        raise SystemExit(f"{name}: first chunk is not JSON")
    if 20 + json_length > len(data):
        raise SystemExit(f"{name}: JSON chunk extends beyond file")
    raw_json = data[20 : 20 + json_length].rstrip(b" \t\r\n\0")
    try:
        return json.loads(raw_json.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SystemExit(f"{name}: invalid glTF JSON: {exc}") from exc


def main() -> None:
    base_license = (ASSETS / "LICENSE-BASE-CHARACTERS.txt").read_text(
        encoding="utf-8"
    )
    animation_license = (ASSETS / "LICENSE-ANIMATIONS.txt").read_text(
        encoding="utf-8"
    )
    for label, body in (
        ("base character", base_license),
        ("animation library", animation_license),
    ):
        if (
            "CC0 1.0 Universal" not in body
            or "creativecommons.org/publicdomain/zero/1.0" not in body
        ):
            raise SystemExit(f"{label}: CC0 license text is missing or invalid")

    for filename, spec in EXPECTED.items():
        path = ASSETS / filename
        if not path.is_file():
            raise SystemExit(f"Missing required asset: {path}")
        data = path.read_bytes()
        if len(data) != spec["size"]:
            raise SystemExit(
                f"{filename}: unexpected size {len(data)}; expected {spec['size']}"
            )
        actual_sha = git_blob_sha1(data)
        if actual_sha != spec["git_blob_sha1"]:
            raise SystemExit(
                f"{filename}: Git blob SHA mismatch ({actual_sha})"
            )
        document = read_glb_json(data, filename)
        meshes = len(document.get("meshes", []))
        skins = len(document.get("skins", []))
        animations = len(document.get("animations", []))
        if spec["requires_mesh"] and meshes == 0:
            raise SystemExit(f"{filename}: no mesh data found")
        if spec["requires_skin"] and skins == 0:
            raise SystemExit(f"{filename}: no skinned humanoid rig found")
        if spec["requires_animations"] and animations == 0:
            raise SystemExit(f"{filename}: no animation clips found")
        print(
            f"ASSET_OK {filename}: bytes={len(data)} meshes={meshes} "
            f"skins={skins} animations={animations} git_blob_sha1={actual_sha}"
        )

    manifest = ROOT / "assets" / "asset_manifest.csv"
    manifest_text = manifest.read_text(encoding="utf-8")
    for asset_id in ("quaternius_hero_rig", "quaternius_humanoid_animations"):
        if asset_id not in manifest_text:
            raise SystemExit(f"Asset manifest is missing {asset_id}")
    print("QUALITY_ASSET_MANIFEST_OK")
    print("QUALITY_ASSET_SOURCE_VALIDATION_OK")


if __name__ == "__main__":
    main()

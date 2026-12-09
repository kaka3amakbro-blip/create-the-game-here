#!/usr/bin/env python3
"""Verify original, uncompressed Quaternius Standard glTF files and every dependency."""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "assets" / "world" / "quaternius" / "nature"
LICENSE_PATH = ROOT / "assets" / "world" / "quaternius" / "licenses" / "Stylized_Nature_MegaKit_Standard_LICENSE.txt"
MANIFEST_PATH = ROOT / "assets" / "asset_manifest.csv"
SOURCE_REPOSITORY = "Julien-Turcotte/BongBongAdventure"
SOURCE_COMMIT = "1e8806a1263124a5985ccaed095b129a3435ff2d"
SOURCE_URL = "https://quaternius.com/packs/stylizednaturemegakit.html"

MODELS = {
    "Bush_Common.gltf": (2101, "46023123dbdfe3e0b47f4e9408c070ffa79f3f3d"),
    "Bush_Common_Flowers.gltf": (3654, "da4f574cbe737ab818bbb7b9a98422bddff0faf5"),
    "CommonTree_1.gltf": (3869, "29d47d261ba1920b05d2a19724273d311bef6f75"),
    "CommonTree_2.gltf": (3866, "f6124ff3d5743ae69cef6b7c25e476a65dba9857"),
    "CommonTree_3.gltf": (3864, "9e75eb2b8c5992ff21de511e5de2c6314e4141da"),
    "DeadTree_1.gltf": (2206, "cd7f2b7c88103e0be681dffaccde817a9dacd698"),
    "Fern_1.gltf": (2058, "2be91c742acf0c19f6b5a5195ac5070e9dbd56b2"),
    "Flower_3_Group.gltf": (3629, "e1e083986d17ba0362349e83256e1f38bf8b8d30"),
    "Flower_4_Group.gltf": (3645, "e879edff650235039d7386ee7fa6093e38cf1de5"),
    "Grass_Common_Short.gltf": (2023, "ae463641600b0da02b8ced864e79e33a84138e60"),
    "Mushroom_Common.gltf": (1822, "3d660b26bdf9a7f6cce9e7ca70d7365d799b92cd"),
    "Pine_1.gltf": (3832, "28011ce49dbbfef5a9493caa2b4936c9a426fab0"),
    "Pine_2.gltf": (3833, "74bd68b421d2bcc3c79712a0de62c7cb037eff9d"),
    "RockPath_Round_Small_1.gltf": (1871, "b28029fce447d47109fb6fcdee3da966bfd07333"),
    "Rock_Medium_1.gltf": (1831, "9771563167e576958cfd3815aaf30503dea3435a"),
    "Rock_Medium_2.gltf": (1825, "233555e560a82aea4a9e5b35b2fac1a480794501"),
    "TwistedTree_1.gltf": (3819, "77ee3ea7854e57c749094bbffe223ce672ac85c7"),
    "TwistedTree_2.gltf": (3815, "97db482d8ad797029556e486cb5eb5f9bf94d19d"),
}

DEPENDENCIES = {
    "Bush_Common.bin": (91800, "c594b0091a4644b0236e287cf43cb1c94a8825c7"),
    "Bush_Common_Flowers.bin": (128928, "9b3947d7b608f0df90082c83d26c21dea72f8e68"),
    "CommonTree_1.bin": (491576, "75aa9558adab7ca8405e90098d305b6db6bdd425"),
    "CommonTree_2.bin": (423024, "d403b0998a02e845d599f326fa92506e0d989055"),
    "CommonTree_3.bin": (296984, "3af9057ac0672d5d4ced0ccff459533236813a23"),
    "DeadTree_1.bin": (422744, "fedbfce5fbf1e1695b254d8ce930daf0534609b7"),
    "Fern_1.bin": (11448, "8712382dcdcf5a335e0bba000060acf285e918a0"),
    "Flower_3_Group.bin": (27772, "faa36e37db8a5fb8b0a29e382b27b2184a832be6"),
    "Flower_4_Group.bin": (62220, "f0b3ca4d07723d6e56cd1491720dff9effab1732"),
    "Grass_Common_Short.bin": (7052, "82f7730d7cad83a4ebdeab3810d18ea2c0b0f8a8"),
    "Mushroom_Common.bin": (23040, "b99724f959a5cb70937d8c6f830484d13e04b100"),
    "Pine_1.bin": (275492, "3a4fda56c8b4c4473a8cf2b8cbb89f031181ec31"),
    "Pine_2.bin": (258336, "d7008b5e8de633f5bb242435a340c17eda09a434"),
    "RockPath_Round_Small_1.bin": (71140, "672cd2b01200efdc25588c7caea9110a2f9c2a23"),
    "Rock_Medium_1.bin": (13284, "3b8d132a71b30b62787e206ee6b517097370267a"),
    "Rock_Medium_2.bin": (9432, "064074dca1028d3eb965b93be24da19710f44b55"),
    "TwistedTree_1.bin": (732456, "4362f44bcefb925900c8d72e3770b25f73215ad2"),
    "TwistedTree_2.bin": (698340, "520f5ade232ba79e195dbc10caf0782bff5739f8"),
    "Bark_DeadTree.png": (4228870, "dde202f82fa92a23ae0c6a7e647575427925bd9b"),
    "Bark_DeadTree_Normal.png": (5728199, "7c2fc355e3e0c505c735bc4b53daef9811988cd1"),
    "Bark_NormalTree.png": (3894788, "5f4779bb5ac4b2ca0e4fde10fbe978618701f50a"),
    "Bark_NormalTree_Normal.png": (4384496, "4340b4ceb503c159f3971661c32837d62594c437"),
    "Bark_TwistedTree.png": (4630805, "71fe231c19d2c6407d07ec5f81947793b1593149"),
    "Bark_TwistedTree_Normal.png": (5728199, "7c2fc355e3e0c505c735bc4b53daef9811988cd1"),
    "Flowers.png": (444609, "82204190bd75bbaac6965f6d6e666191ae6b1c12"),
    "Grass.png": (33605, "b401c27a22716d76e28a5c29a08c67ded76f437c"),
    "Leaf_Pine_C.png": (70055, "9d1e0ac888b48fcf8c9b93ddcbf4a55cbbf2b096"),
    "Leaves.png": (2586432, "e2bd85a2af2d72434f1417bd401b73f86e7b4e7c"),
    "Leaves_NormalTree_C.png": (158796, "2be63afb03ebca66cedd7a10bb1ea1a39c41851d"),
    "Leaves_TwistedTree_C.png": (70353, "3897e2f090e5ebc305caba3f4ea7a3f8497ed090"),
    "Mushrooms.png": (1208660, "c5d11a30eba20a5659dfbffe8203c7b7d0dd60c5"),
    "PathRocks_Diffuse.png": (811732, "02bf5f5fdef2c7c0363b259254bb724284c24924"),
    "Rocks_Diffuse.png": (2517398, "fff5ca5c5df17ac2b1166ff14ffbd26306558d2d"),
}

LICENSE_EXPECTED = (830, "ff08589da5d8b7bf98085bc140da4a4811949592")


def git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


def verify_file(filename: str, expected: tuple[int, str]) -> bytes:
    path = ASSET_DIR / filename
    if not path.is_file():
        raise SystemExit(f"Missing original Quaternius dependency: {filename}")
    data = path.read_bytes()
    expected_size, expected_sha = expected
    if len(data) != expected_size:
        raise SystemExit(f"{filename}: byte length {len(data)} != {expected_size}")
    actual_sha = git_blob_sha1(data)
    if actual_sha != expected_sha:
        raise SystemExit(f"{filename}: source Git blob SHA mismatch: {actual_sha}")
    return data


def register_manifest_rows() -> None:
    existing = set()
    with MANIFEST_PATH.open("r", encoding="utf-8", newline="") as stream:
        for row in csv.DictReader(stream):
            existing.add(row["asset_id"])
    with MANIFEST_PATH.open("a", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        for filename in (*MODELS.keys(), *DEPENDENCIES.keys()):
            asset_id = "quaternius_nature_" + filename.rsplit(".", 1)[0].lower()
            if asset_id in existing:
                continue
            role = "model" if filename.endswith(".gltf") else "shared texture or geometry dependency"
            writer.writerow([
                asset_id,
                f"assets/world/quaternius/nature/{filename}",
                f"Quaternius Stylized Nature MegaKit Standard via pinned {SOURCE_REPOSITORY}@{SOURCE_COMMIT}; upstream {SOURCE_URL}",
                "CC0 1.0 Universal",
                f"Original glTF dependency; {role}; source hash verified",
            ])


def main() -> None:
    licence_data = (ASSET_DIR.parent / "licenses" / LICENSE_PATH.name).read_bytes() if False else LICENSE_PATH.read_bytes()
    if len(licence_data) != LICENSE_EXPECTED[0] or git_blob_sha1(licence_data) != LICENSE_EXPECTED[1]:
        raise SystemExit("Quaternius Standard licence text does not match the pinned source.")
    licence_text = licence_data.decode("utf-8")
    for token in ("CC0 1.0 Universal", "creativecommons.org/publicdomain/zero/1.0", "Quaternius"):
        if token not in licence_text:
            raise SystemExit(f"Quaternius Standard licence is missing: {token}")

    for filename, spec in DEPENDENCIES.items():
        verify_file(filename, spec)
    for filename, spec in MODELS.items():
        gltf_data = verify_file(filename, spec)
        try:
            document = json.loads(gltf_data.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise SystemExit(f"{filename}: invalid glTF JSON: {exc}") from exc
        if document.get("asset", {}).get("version") != "2.0":
            raise SystemExit(f"{filename}: expected standard glTF 2.0")
        if not document.get("meshes"):
            raise SystemExit(f"{filename}: no glTF mesh found")
        for buffer in document.get("buffers", []):
            dependency = buffer.get("uri")
            if dependency not in DEPENDENCIES:
                raise SystemExit(f"{filename}: unverified buffer dependency {dependency}")
        for image in document.get("images", []):
            dependency = image.get("uri")
            if dependency not in DEPENDENCIES:
                raise SystemExit(f"{filename}: unverified image dependency {dependency}")
        print(
            f"NATURE_GLTF_SOURCE_OK {filename}: "
            f"meshes={len(document['meshes'])} buffers={len(document.get('buffers', []))} "
            f"images={len(document.get('images', []))}"
        )

    register_manifest_rows()
    print(f"NATURE_ASSET_LICENSE_OK: CC0 1.0; source commit {SOURCE_COMMIT}")
    print(f"NATURE_ASSET_DEPENDENCIES_OK: {len(MODELS)} glTF, {len(DEPENDENCIES)} data/texture files")
    print("NATURE_ASSET_MANIFEST_OK")
    print("NATURE_ASSET_SOURCE_VALIDATION_OK")


if __name__ == "__main__":
    main()

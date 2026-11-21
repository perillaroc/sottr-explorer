# -*- coding: utf-8 -*-
"""Capture and verify optional-category / DLC reference evidence.

``check`` reads only committed files, so CI does not need the private saves:

  py -3 data/catalog/optional_references.py check

``capture`` regenerates the evidence from two CLI analysis outputs and the 100%
reference saves; it is a development tool:

  py -3 data/catalog/optional_references.py capture \
      <medium-analysis.json> <medium-save1.dat> \
      <ngplus-analysis.json> <ngplus-save1.dat>

The evidence records the complete ID sets observed in the reference saves. It does
not claim those categories count toward 100%; it only fixes their totals so the UI
does not treat catalog counts as unverified denominators.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CATALOG_PATH = ROOT / "data" / "catalog" / "collectibles_catalog.json"
REFERENCE_SETS_PATH = ROOT / "data" / "metadata" / "reference_sets.json"
EVIDENCE_PATH = HERE / "optional_reference_evidence.json"

SAVE_MEDIUM = "stella-100-percent-medium"
SAVE_NGPLUS = "stella-ngplus-deadly-obsession-100pct-all-dlc"
REFERENCE_SAVES = {
    SAVE_MEDIUM: {"mode": "campaign", "dlc": "none"},
    SAVE_NGPLUS: {"mode": "ngplus", "dlc": "all"},
}
OPTIONAL_CATEGORIES = ("explorer_backpacks", "archivist_maps", "crypt_entrances")
ID_RE = re.compile(r"^0x[0-9A-F]{8}$")
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


class EvidenceError(Exception):
    pass


def normalize_id(raw: str) -> str:
    """`0x` + 8 位大写十六进制；与图鉴键和界面归一化一致。"""
    text = raw.strip()
    if text[:2].lower() == "0x":
        return "0x" + text[2:].upper()
    return text.upper()


def load_json(path: Path) -> dict:
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def catalog_maps(catalog: dict) -> tuple[dict[str, dict], dict[str, int], dict[str, int]]:
    items = {normalize_id(item_id): item for item_id, item in catalog.get("items", {}).items()}
    category_counts = {
        category["id"]: category["count"] for category in catalog.get("categories", [])
    }
    dlc_collection_counts: dict[str, int] = {}
    for item in items.values():
        if item.get("is_dlc"):
            collection = item.get("collection") or "DLC_UNKNOWN"
            dlc_collection_counts[collection] = dlc_collection_counts.get(collection, 0) + 1
    return items, category_counts, dlc_collection_counts


def reference_hashes() -> set[str]:
    dataset = load_json(REFERENCE_SETS_PATH)
    hashes: set[str] = set()
    for reference_set in dataset.get("reference_sets", {}).values():
        hashes.update(reference_set.get("source_save_hashes", []))
    return hashes


def observed_ids(report: dict) -> set[str]:
    records = report.get("observations", {}).get("inventory", {}).get("records", [])
    return {
        normalize_id(record["internal_id"])
        for record in records
        if isinstance(record.get("internal_id"), str)
    }


def reference_report(analysis: dict) -> dict:
    matches = []
    for result in analysis.get("results", []):
        if result.get("input_ref") != "save1.dat":
            continue
        report = result.get("report") or {}
        overall = report.get("observations", {}).get("overall_completion", {})
        inventory = report.get("observations", {}).get("inventory", {})
        if overall.get("value") == 100.0 and inventory.get("inventory_complete") is True:
            matches.append(report)
    if len(matches) != 1:
        raise EvidenceError(
            f"需要恰好一个 save1.dat 的 100% 完整分析结果，实际 {len(matches)} 个"
        )
    return matches[0]


def capture(args: list[str]) -> int:
    if len(args) != 4:
        print(
            "用法：optional_references.py capture "
            "<medium-analysis.json> <medium-save1.dat> "
            "<ngplus-analysis.json> <ngplus-save1.dat>",
            file=sys.stderr,
        )
        return 2

    catalog = load_json(CATALOG_PATH)
    items, category_counts, dlc_collection_counts = catalog_maps(catalog)
    allowed_hashes = reference_hashes()
    pairs = [
        (SAVE_MEDIUM, Path(args[0]), Path(args[1])),
        (SAVE_NGPLUS, Path(args[2]), Path(args[3])),
    ]

    observed: dict[str, set[str]] = {}
    saves: dict[str, dict] = {}
    for save_id, analysis_path, save_path in pairs:
        digest = sha256_file(save_path)
        if digest not in allowed_hashes:
            raise EvidenceError(f"{save_id}: SHA-256 不在 reference_sets.source_save_hashes 中")
        observed[save_id] = observed_ids(reference_report(load_json(analysis_path)))
        saves[save_id] = {
            "sha256": digest,
            "mode": REFERENCE_SAVES[save_id]["mode"],
            "dlc": REFERENCE_SAVES[save_id]["dlc"],
        }

    categories: dict[str, dict] = {}
    for category_id in OPTIONAL_CATEGORIES:
        expected = category_counts.get(category_id)
        if expected is None:
            raise EvidenceError(f"{category_id}: 图鉴中没有该类别")
        sets = {
            save_id: {
                item_id
                for item_id in ids
                if items.get(item_id, {}).get("category") == category_id
            }
            for save_id, ids in observed.items()
        }
        if sets[SAVE_MEDIUM] != sets[SAVE_NGPLUS]:
            raise EvidenceError(f"{category_id}: 两个参考存档观察到的 ID 集不一致")
        if len(sets[SAVE_MEDIUM]) != expected:
            raise EvidenceError(
                f"{category_id}: 观察到 {len(sets[SAVE_MEDIUM])} 条，图鉴计数 {expected}"
            )
        categories[category_id] = {
            "expected_total": expected,
            "observed_in": [SAVE_MEDIUM, SAVE_NGPLUS],
            "ids": sorted(sets[SAVE_MEDIUM]),
        }

    ngplus_ids = observed[SAVE_NGPLUS]
    dlc_ids = {item_id for item_id in ngplus_ids if items.get(item_id, {}).get("is_dlc")}
    expected_dlc = catalog.get("totals", {}).get("dlc")
    if expected_dlc is None:
        raise EvidenceError("图鉴缺少 totals.dlc")
    if len(dlc_ids) != expected_dlc:
        raise EvidenceError(f"DLC: 观察到 {len(dlc_ids)} 条，图鉴计数 {expected_dlc}")

    collections: dict[str, dict] = {}
    for collection_id, expected in sorted(dlc_collection_counts.items()):
        ids = {
            item_id
            for item_id in dlc_ids
            if items.get(item_id, {}).get("collection") == collection_id
        }
        if len(ids) != expected:
            raise EvidenceError(
                f"{collection_id}: 观察到 {len(ids)} 条，图鉴计数 {expected}"
            )
        collections[collection_id] = {
            "expected_total": expected,
            "ids": sorted(ids),
        }

    evidence = {
        "schema_version": "1.0.0",
        "evidence_version": "1.0.0",
        "catalog_version": catalog.get("catalog_version"),
        "reference_saves": saves,
        "categories": categories,
        "dlc": {
            "expected_total": expected_dlc,
            "observed_in": [SAVE_NGPLUS],
            "ids": sorted(dlc_ids),
            "collections": collections,
        },
    }
    EVIDENCE_PATH.write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(
        "wrote "
        f"{EVIDENCE_PATH.relative_to(ROOT)}: "
        f"categories={len(categories)} dlc={expected_dlc} saves={len(saves)}"
    )
    return 0


def require(condition: bool, message: str, errors: list[str]) -> None:
    if not condition:
        errors.append(message)


def check() -> int:
    errors: list[str] = []
    catalog = load_json(CATALOG_PATH)
    evidence = load_json(EVIDENCE_PATH)
    items, category_counts, dlc_collection_counts = catalog_maps(catalog)
    allowed_hashes = reference_hashes()

    require(
        evidence.get("schema_version") == "1.0.0",
        f"schema_version={evidence.get('schema_version')!r}，期望 '1.0.0'",
        errors,
    )
    require(bool(evidence.get("evidence_version")), "evidence_version 为空", errors)
    require(
        evidence.get("catalog_version") == catalog.get("catalog_version"),
        "catalog_version 与图鉴不一致",
        errors,
    )

    saves = evidence.get("reference_saves", {})
    require(set(saves) == set(REFERENCE_SAVES), "reference_saves 与预期存档集合不一致", errors)
    for save_id, expected in REFERENCE_SAVES.items():
        entry = saves.get(save_id)
        if not isinstance(entry, dict):
            continue
        digest = entry.get("sha256")
        require(
            isinstance(digest, str) and SHA256_RE.match(digest) is not None,
            f"{save_id}: sha256 格式非法",
            errors,
        )
        if isinstance(digest, str):
            require(
                digest in allowed_hashes,
                f"{save_id}: sha256 不在 reference_sets.source_save_hashes 中",
                errors,
            )
        require(entry.get("mode") == expected["mode"], f"{save_id}: mode 不一致", errors)
        require(entry.get("dlc") == expected["dlc"], f"{save_id}: dlc 不一致", errors)

    categories = evidence.get("categories", {})
    require(
        set(categories) == set(OPTIONAL_CATEGORIES),
        "categories 与预期可选类别不一致",
        errors,
    )
    for category_id in OPTIONAL_CATEGORIES:
        entry = categories.get(category_id)
        expected = category_counts.get(category_id)
        if not isinstance(entry, dict) or expected is None:
            continue
        require(
            entry.get("expected_total") == expected,
            f"{category_id}: expected_total 与图鉴计数不一致",
            errors,
        )
        ids = entry.get("ids", [])
        require(isinstance(ids, list), f"{category_id}: ids 必须是数组", errors)
        if isinstance(ids, list):
            require(len(ids) == expected, f"{category_id}: ids 数量不等于图鉴计数", errors)
            if all(isinstance(item_id, str) for item_id in ids):
                require(len(set(ids)) == len(ids), f"{category_id}: ids 有重复", errors)
                require(ids == sorted(ids), f"{category_id}: ids 未排序", errors)
            for item_id in ids:
                if not isinstance(item_id, str) or ID_RE.match(item_id) is None:
                    errors.append(f"{category_id}: 非法 ID {item_id!r}")
                    continue
                item = items.get(item_id)
                if item is None:
                    errors.append(f"{category_id}: {item_id} 不在图鉴中")
                elif item.get("category") != category_id:
                    errors.append(f"{category_id}: {item_id} 类别为 {item.get('category')!r}")
        require(
            entry.get("observed_in") == [SAVE_MEDIUM, SAVE_NGPLUS],
            f"{category_id}: observed_in 必须覆盖两个参考存档",
            errors,
        )

    dlc = evidence.get("dlc", {})
    expected_dlc = catalog.get("totals", {}).get("dlc")
    if not isinstance(dlc, dict) or expected_dlc is None:
        errors.append("缺少 dlc 证据或图鉴 totals.dlc")
    else:
        require(
            dlc.get("expected_total") == expected_dlc,
            "dlc.expected_total 与图鉴 totals.dlc 不一致",
            errors,
        )
        ids = dlc.get("ids", [])
        require(isinstance(ids, list), "dlc.ids 必须是数组", errors)
        if isinstance(ids, list):
            require(len(ids) == expected_dlc, "dlc.ids 数量不等于图鉴 DLC 计数", errors)
            if all(isinstance(item_id, str) for item_id in ids):
                require(len(set(ids)) == len(ids), "dlc.ids 有重复", errors)
                require(ids == sorted(ids), "dlc.ids 未排序", errors)
            for item_id in ids:
                if not isinstance(item_id, str) or ID_RE.match(item_id) is None:
                    errors.append(f"dlc: 非法 ID {item_id!r}")
                    continue
                item = items.get(item_id)
                if item is None:
                    errors.append(f"dlc: {item_id} 不在图鉴中")
                elif not item.get("is_dlc"):
                    errors.append(f"dlc: {item_id} 不是 DLC 条目")
        require(dlc.get("observed_in") == [SAVE_NGPLUS], "dlc.observed_in 必须为全 DLC 存档", errors)

        collections = dlc.get("collections", {})
        require(
            set(collections) == set(dlc_collection_counts),
            "dlc.collections 与图鉴合集不一致",
            errors,
        )
        total = 0
        for collection_id, expected in sorted(dlc_collection_counts.items()):
            entry = collections.get(collection_id)
            if not isinstance(entry, dict):
                continue
            total += entry.get("expected_total", 0)
            require(
                entry.get("expected_total") == expected,
                f"{collection_id}: expected_total 与图鉴计数不一致",
                errors,
            )
            collection_ids = entry.get("ids", [])
            require(
                isinstance(collection_ids, list),
                f"{collection_id}: ids 必须是数组",
                errors,
            )
            if isinstance(collection_ids, list):
                require(
                    len(collection_ids) == expected,
                    f"{collection_id}: ids 数量不等于图鉴计数",
                    errors,
                )
                if all(isinstance(item_id, str) for item_id in collection_ids):
                    require(
                        len(set(collection_ids)) == len(collection_ids),
                        f"{collection_id}: ids 有重复",
                        errors,
                    )
                for item_id in collection_ids:
                    if not isinstance(item_id, str) or ID_RE.match(item_id) is None:
                        errors.append(f"{collection_id}: 非法 ID {item_id!r}")
                        continue
                    item = items.get(item_id)
                    if item is None:
                        errors.append(f"{collection_id}: {item_id} 不在图鉴中")
                    elif item.get("collection") != collection_id or not item.get("is_dlc"):
                        errors.append(f"{collection_id}: {item_id} 不属于该 DLC 合集")
        require(total == expected_dlc, "dlc.collections 合计与 totals.dlc 不一致", errors)

    if errors:
        for error in errors:
            print(f"FAIL {error}", file=sys.stderr)
        print(f"check_optional_references failed: {len(errors)} 项", file=sys.stderr)
        return 1
    print(
        "optional references: "
        f"categories={len(categories)} "
        f"ids={sum(len(entry.get('ids', [])) for entry in categories.values())} "
        f"dlc={dlc.get('expected_total')} saves={len(saves)}"
    )
    print("check 通过：参考证据、来源哈希与图鉴计数一致")
    return 0


def main() -> int:
    args = sys.argv[1:]
    if not args or args[0] == "check":
        return check()
    if args[0] == "capture":
        try:
            return capture(args[1:])
        except EvidenceError as error:
            print(f"capture failed: {error}", file=sys.stderr)
            return 1
    print("用法：optional_references.py [check] | capture <4 个参数>", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

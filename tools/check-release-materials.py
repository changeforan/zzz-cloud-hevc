#!/usr/bin/env python3
"""Check release evidence without executing or modifying candidate materials."""

import argparse
import csv
import fnmatch
import hashlib
import json
import os
from pathlib import Path
import sys


FIELDS = (
    "component", "version", "binary_paths", "upstream_revision", "source_origin",
    "source_sha256", "local_patches", "license_evidence", "notice_paths",
    "source_delivery", "build_recipe", "review_evidence", "status",
    "unresolved_gaps", "source_requirement", "binary_sha256",
)
STATUSES = {"pending", "reviewed", "verified", "blocked"}
REQUIRED_SOURCE = {"required"}
UNKNOWN = {"", "unknown", "pending", "none"}


class EvidenceError(Exception):
    pass


def values(value):
    return [item.strip() for item in value.split(";") if item.strip()]


def safe_relative(value):
    path = Path(value)
    if not value or path.is_absolute() or ".." in path.parts:
        raise EvidenceError(f"unsafe path: {value!r}")
    return path


def under(root, relative):
    root = root.resolve()
    path = (root / safe_relative(relative)).resolve(strict=False)
    try:
        path.relative_to(root)
    except ValueError as exc:
        raise EvidenceError(f"path escapes root: {relative!r}") from exc
    return path


def ensure_no_symlink_escape(root, relative):
    root = root.resolve()
    current = root
    for part in safe_relative(relative).parts:
        current /= part
        if current.is_symlink():
            target = current.resolve(strict=False)
            try:
                target.relative_to(root)
            except ValueError as exc:
                raise EvidenceError(f"symlink escapes root: {relative!r}") from exc


def existing(root, expression):
    safe_relative(expression.replace("**", "placeholder").replace("*", "placeholder"))
    matches = []
    for path in root.glob(expression):
        relative = path.relative_to(root).as_posix()
        ensure_no_symlink_escape(root, relative)
        if path.is_file():
            matches.append(path)
    return matches


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def validate_rows(path):
    errors = []
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        missing = [field for field in FIELDS if field not in (reader.fieldnames or [])]
        if missing:
            return [], [f"inventory missing columns: {', '.join(missing)}"]
        rows = list(reader)
    seen = set()
    for number, row in enumerate(rows, 2):
        name = row["component"].strip()
        if not name:
            errors.append(f"row {number}: component is empty")
        if name in seen:
            errors.append(f"row {number}: duplicate component {name!r}")
        seen.add(name)
        if row["status"] not in STATUSES:
            errors.append(f"row {number}: invalid status {row['status']!r}")
        if row["source_requirement"] not in {"required", "notice-only", "not-required"}:
            errors.append(f"row {number}: invalid source_requirement")
        for field in ("binary_paths", "local_patches", "license_evidence",
                      "notice_paths", "source_delivery", "build_recipe",
                      "review_evidence"):
            for item in values(row[field]):
                if item not in UNKNOWN:
                    try:
                        safe_relative(item)
                    except EvidenceError as exc:
                        errors.append(f"row {number}: {exc}")
    return rows, errors


def check_materials(rows, candidate, source, manifest, strict):
    errors = []
    candidate = candidate.resolve() if candidate else None
    source = source.resolve() if source else None
    if strict and (not candidate or not source):
        errors.append("strict mode requires --candidate-root and --source-root")
    if candidate and not candidate.is_dir():
        errors.append(f"candidate root is not a directory: {candidate}")
    if source and not source.is_dir():
        errors.append(f"source root is not a directory: {source}")

    manifest_data = None
    if manifest:
        try:
            manifest_data = json.loads(manifest.read_text(encoding="utf-8"))
            if not isinstance(manifest_data, dict) or manifest_data.get("schema_version") != 1:
                errors.append("manifest must be a schema_version 1 object")
            if not isinstance(manifest_data.get("files"), dict):
                errors.append("manifest must contain a files object")
            if "source_bundle" in manifest_data and not isinstance(manifest_data["source_bundle"], dict):
                errors.append("manifest source_bundle must be an object")
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"cannot read manifest: {exc}")
    for root in (candidate, source):
        if root:
            for marker in root.rglob("LOCAL-TEST-ONLY.txt"):
                errors.append(f"local-only marker present: {marker}")

    for row in rows:
        label = row["component"]
        pending = row["status"] in {"pending", "blocked"} or row["unresolved_gaps"].strip() not in UNKNOWN
        if strict and pending:
            errors.append(f"{label}: unresolved status or gap")
        if strict and row["status"] != "verified":
            errors.append(f"{label}: strict mode requires status=verified")
        if strict and row["review_evidence"].strip() in UNKNOWN:
            errors.append(f"{label}: explicit review_evidence is required")
        if row["source_requirement"] == "required" and strict and row["source_origin"] in UNKNOWN:
            errors.append(f"{label}: source origin is unknown")
        if strict and row["source_requirement"] == "required" and row["source_delivery"].strip() in UNKNOWN:
            errors.append(f"{label}: source delivery is missing")
        if strict and row["source_requirement"] != "required" and row["notice_paths"].strip() in UNKNOWN:
            errors.append(f"{label}: notice evidence is missing")
        for field, root in (("binary_paths", candidate), ("license_evidence", candidate),
                            ("notice_paths", candidate), ("local_patches", source),
                            ("build_recipe", source), ("review_evidence", source)):
            if not root:
                continue
            for item in values(row[field]):
                if item in UNKNOWN:
                    continue
                try:
                    found = existing(root, item)
                except EvidenceError as exc:
                    errors.append(f"{label}: {exc}")
                    continue
                if not found:
                    if strict:
                        errors.append(f"{label}: missing {field} material {item!r}")
        delivery = row["source_delivery"].strip()
        if source and delivery not in UNKNOWN and delivery != "not-required":
            for item in values(delivery):
                try:
                    paths = existing(source, item)
                except EvidenceError as exc:
                    errors.append(f"{label}: {exc}")
                    continue
                if not paths and strict:
                    errors.append(f"{label}: missing source delivery {item!r}")
                expected = row["source_sha256"].strip().lower()
                if expected not in UNKNOWN and len(paths) == 1 and digest(paths[0]) != expected:
                    errors.append(f"{label}: source checksum mismatch for {item!r}")
        if candidate and row["binary_sha256"].strip().lower() not in UNKNOWN:
            expected = row["binary_sha256"].strip().lower()
            try:
                paths = existing(candidate, row["binary_paths"])
            except EvidenceError as exc:
                errors.append(f"{label}: {exc}")
                continue
            if len(paths) == 1 and digest(paths[0]) != expected:
                errors.append(f"{label}: binary checksum mismatch")
            elif not paths and strict:
                errors.append(f"{label}: binary checksum has no matching file")
    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", type=Path, default=Path("packaging/release-components.csv"))
    parser.add_argument("--candidate-root", type=Path)
    parser.add_argument("--source-root", type=Path)
    parser.add_argument("--manifest", type=Path)
    parser.add_argument("--mode", choices=("inventory", "candidate", "strict"), default="inventory")
    args = parser.parse_args(argv)
    rows, errors = validate_rows(args.inventory)
    if not errors and args.mode != "inventory":
        errors.extend(check_materials(rows, args.candidate_root, args.source_root,
                                      args.manifest, args.mode == "strict"))
    print(f"Checked {len(rows)} component records in {args.inventory}")
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Structural evidence checks passed; this does not prove legal compliance,")
    print("source-to-binary equivalence, inventory completeness, or absence of credentials.")
    if args.mode == "candidate":
        print("Candidate mode permits pending evidence and is not public-release approval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

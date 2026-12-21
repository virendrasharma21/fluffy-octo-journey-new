from __future__ import annotations

import json
from pathlib import Path

from tracer_kb.pipeline.staging import discard, promote, read_current, write_staging


def test_write_staging_atomic_creates_file(tmp_path: Path) -> None:
    staging = tmp_path / "dkg_enriched.staging.json"
    data = {"schema_version": 1, "variables": [{"node_id": "var:x"}]}
    write_staging(data, staging)
    assert staging.exists()
    assert not (tmp_path / "dkg_enriched.staging.json.tmp").exists()
    with open(staging, encoding="utf-8") as fh:
        assert json.load(fh) == data


def test_write_staging_overwrites_existing(tmp_path: Path) -> None:
    staging = tmp_path / "staging.json"
    write_staging({"v": 1}, staging)
    write_staging({"v": 2}, staging)
    with open(staging, encoding="utf-8") as fh:
        assert json.load(fh)["v"] == 2


def test_promote_with_backup(tmp_path: Path) -> None:
    main = tmp_path / "dkg.json"
    staging = tmp_path / "dkg.staging.json"
    with open(main, "w", encoding="utf-8") as fh:
        json.dump({"v": "old"}, fh)
    write_staging({"v": "new"}, staging)

    promote(staging, main, keep_backup=True)

    assert main.exists()
    assert not staging.exists()
    backup = main.with_suffix(main.suffix + ".bak")
    assert backup.exists()
    with open(main, encoding="utf-8") as fh:
        assert json.load(fh)["v"] == "new"
    with open(backup, encoding="utf-8") as fh:
        assert json.load(fh)["v"] == "old"


def test_promote_without_backup(tmp_path: Path) -> None:
    main = tmp_path / "dkg.json"
    staging = tmp_path / "dkg.staging.json"
    with open(main, "w", encoding="utf-8") as fh:
        json.dump({"v": "old"}, fh)
    write_staging({"v": "new"}, staging)

    promote(staging, main, keep_backup=False)

    assert main.exists()
    assert not staging.exists()
    assert not main.with_suffix(main.suffix + ".bak").exists()


def test_promote_no_staging_is_noop(tmp_path: Path) -> None:
    main = tmp_path / "dkg.json"
    staging = tmp_path / "dkg.staging.json"
    with open(main, "w", encoding="utf-8") as fh:
        json.dump({"v": "old"}, fh)
    promote(staging, main)
    with open(main, encoding="utf-8") as fh:
        assert json.load(fh)["v"] == "old"


def test_promote_with_no_main(tmp_path: Path) -> None:
    main = tmp_path / "dkg.json"
    staging = tmp_path / "dkg.staging.json"
    write_staging({"v": "new"}, staging)
    promote(staging, main)
    assert main.exists()
    assert not staging.exists()


def test_discard_removes_staging(tmp_path: Path) -> None:
    staging = tmp_path / "dkg.staging.json"
    write_staging({"v": 1}, staging)
    discard(staging)
    assert not staging.exists()


def test_discard_noop_when_missing(tmp_path: Path) -> None:
    staging = tmp_path / "dkg.staging.json"
    discard(staging)  # must not raise
    assert not staging.exists()


def test_read_current_prefers_staging(tmp_path: Path) -> None:
    main = tmp_path / "dkg.json"
    staging = tmp_path / "dkg.staging.json"
    with open(main, "w", encoding="utf-8") as fh:
        json.dump({"v": "main"}, fh)
    write_staging({"v": "staging"}, staging)

    data, source = read_current(main, staging)
    assert source == "staging"
    assert data["v"] == "staging"


def test_read_current_falls_back_to_main(tmp_path: Path) -> None:
    main = tmp_path / "dkg.json"
    staging = tmp_path / "dkg.staging.json"
    with open(main, "w", encoding="utf-8") as fh:
        json.dump({"v": "main"}, fh)
    data, source = read_current(main, staging)
    assert source == "main"
    assert data["v"] == "main"

"""Unit tests for the gallery image quota tracker and scene queue."""

from datetime import datetime, timedelta, timezone
from pathlib import Path

from scripts.art_gen.gallery_queue import (
    next_pending_shots,
    parse_retry_after,
    quota_seconds_remaining,
    sync_queue,
)


def test_parse_retry_after_variants():
    assert abs(parse_retry_after("retry after 4h56m58.205s") - (4 * 3600 + 56 * 60 + 58.205)) < 0.01
    assert abs(parse_retry_after("Quota exceeded: retry after 38m21.68s") - (38 * 60 + 21.68)) < 0.01
    assert abs(parse_retry_after("retry after 45s") - 45.0) < 0.01


def test_quota_seconds_remaining():
    now = datetime(2026, 12, 25, 5, 0, 0, tzinfo=timezone.utc)
    future = (now + timedelta(seconds=120)).isoformat()
    past = (now - timedelta(seconds=10)).isoformat()
    assert quota_seconds_remaining({}, now=now) == 0.0
    assert quota_seconds_remaining({"quota_reset_at": past}, now=now) == 0.0
    assert abs(quota_seconds_remaining({"quota_reset_at": future}, now=now) - 120.0) < 0.01


def test_sync_and_next_skip_existing_files(tmp_path: Path):
    done_file = tmp_path / "gabo" / "a.jpg"
    done_file.parent.mkdir(parents=True)
    done_file.write_bytes(b"jpg")

    queue = {
        "shots": [
            {"id": "a", "batch": 1, "priority": 1, "output": "gabo/a.jpg", "status": "pending"},
            {"id": "b", "batch": 2, "priority": 2, "output": "clara/b.jpg", "status": "pending"},
            {"id": "c", "batch": 2, "priority": 1, "output": "livia/c.jpg", "status": "pending"},
        ]
    }
    done, pending = sync_queue(queue, gallery_dir=tmp_path)
    assert (done, pending) == (1, 2)
    nxt = next_pending_shots(queue, limit=2, gallery_dir=tmp_path)
    assert [s["id"] for s in nxt] == ["c", "b"]

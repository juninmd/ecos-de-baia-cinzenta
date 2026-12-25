"""Track image-generation quota cooldown and ungenerated gallery scenes."""

from __future__ import annotations

import argparse
import json
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUEUE_PATH = ROOT / "scripts" / "data" / "gallery_queue.json"
STATE_PATH = ROOT / "scripts" / "data" / "gallery_quota_state.json"
GALLERY_DIR = ROOT / "docs" / "public" / "cenas" / "galeria_personagens"

_DURATION_RE = re.compile(
    r"(?:(?P<hours>\d+)h)?(?:(?P<minutes>\d+)m)?(?:(?P<seconds>\d+(?:\.\d+)?)s)?"
)


def parse_retry_after(text: str) -> float:
    """Extract retry delay in seconds from strings like 'retry after 38m21.6s'."""
    match = re.search(r"retry\s+after\s+([0-9hms.]+)", text, re.IGNORECASE)
    raw = match.group(1) if match else text.strip()
    dur = _DURATION_RE.fullmatch(raw)
    if not dur or not any(dur.groupdict().values()):
        raise ValueError(f"Could not parse retry duration from: {text!r}")
    hours = int(dur.group("hours") or 0)
    minutes = int(dur.group("minutes") or 0)
    seconds = float(dur.group("seconds") or 0)
    return hours * 3600 + minutes * 60 + seconds


def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return dict(default)
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def quota_seconds_remaining(state: dict, now: datetime | None = None) -> float:
    """Return seconds until quota reset, or 0.0 when ready to generate."""
    reset_at = state.get("quota_reset_at")
    if not reset_at:
        return 0.0
    now = now or datetime.now(timezone.utc)
    target = datetime.fromisoformat(reset_at)
    if target.tzinfo is None:
        target = target.replace(tzinfo=timezone.utc)
    return max(0.0, (target - now).total_seconds())


def sync_queue(queue: dict, gallery_dir: Path = GALLERY_DIR) -> tuple[int, int]:
    """Mark queue entries whose image file exists on disk as done."""
    done_count = 0
    pending_count = 0
    for shot in queue.get("shots", []):
        rel_out = shot["output"]
        if (gallery_dir / rel_out).exists():
            shot["status"] = "done"
            done_count += 1
        elif shot.get("status") != "done":
            shot["status"] = "pending"
            pending_count += 1
        else:
            done_count += 1
    return done_count, pending_count


def next_pending_shots(
    queue: dict, limit: int = 4, gallery_dir: Path = GALLERY_DIR
) -> list[dict]:
    """Return up to `limit` ungenerated shots prioritized by batch and order."""
    pending = [
        shot
        for shot in queue.get("shots", [])
        if shot.get("status") != "done" and not (gallery_dir / shot["output"]).exists()
    ]
    pending.sort(key=lambda s: (s.get("batch", 99), s.get("priority", 99), s["id"]))
    return pending[:limit]


def format_duration(seconds: float) -> str:
    total = int(round(seconds))
    h, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h}h{m:02d}m{s:02d}s"
    return f"{m}m{s:02d}s"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Gallery image quota and queue tracker")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("status")
    sub.add_parser("sync")
    nxt = sub.add_parser("next")
    nxt.add_argument("--limit", type=int, default=4)
    cd = sub.add_parser("set-cooldown")
    cd.add_argument("message", help="Error string containing 'retry after XhYmZs'")
    sub.add_parser("clear-cooldown")
    args = parser.parse_args(argv)

    queue = load_json(QUEUE_PATH, {"shots": []})
    state = load_json(STATE_PATH, {"quota_reset_at": None, "last_error": None})

    if args.cmd == "set-cooldown":
        delay = parse_retry_after(args.message)
        reset_at = datetime.now(timezone.utc) + timedelta(seconds=delay)
        state["quota_reset_at"] = reset_at.isoformat()
        state["last_error"] = args.message
        save_json(STATE_PATH, state)
        print(f"COOLDOWN_SET reset_at={state['quota_reset_at']} wait={format_duration(delay)}")
        return 0

    if args.cmd == "clear-cooldown":
        state["quota_reset_at"] = None
        state["last_error"] = None
        save_json(STATE_PATH, state)
        print("COOLDOWN_CLEARED")
        return 0

    done, pending = sync_queue(queue)
    if args.cmd == "sync":
        save_json(QUEUE_PATH, queue)
        print(f"SYNCED done={done} pending={pending}")
        return 0

    rem = quota_seconds_remaining(state)
    if args.cmd == "status":
        ready = "READY" if rem <= 0 else f"WAIT {format_duration(rem)} ({int(rem)}s)"
        print(f"QUOTA: {ready} | DONE: {done} | PENDING: {pending}")
        for shot in next_pending_shots(queue, limit=4):
            print(f"  - [batch {shot['batch']}] {shot['id']} ({shot['character']} / {shot['phase']})")
        return 0

    if rem > 0:
        print(f"QUOTA_WAIT seconds={int(rem)} remaining={format_duration(rem)}")
        return 2
    print(json.dumps(next_pending_shots(queue, limit=args.limit), indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

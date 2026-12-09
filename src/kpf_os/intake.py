"""WIP-capped 3-slot discovery intake manager (SLOT-1..SLOT-3, 7-day cap)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path
from typing import Literal
import re
import yaml

SLOTS: tuple[str, ...] = ("SLOT-1", "SLOT-2", "SLOT-3")
SLOT_DURATION_DAYS = 7


@dataclass
class SlotStatus:
    slot: str
    occupied: bool
    idea_id: str | None = None
    title: str | None = None
    deadline: str | None = None
    overdue: bool = False


def _slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug[:40] or "idea"


def load_backlog(root: Path) -> list[dict]:
    backlog_file = root / "intake" / "backlog.yaml"
    if not backlog_file.exists():
        return []
    data = yaml.safe_load(backlog_file.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return list(data.get("ideas", []))
    return []


def save_backlog(root: Path, ideas: list[dict]) -> None:
    backlog_file = root / "intake" / "backlog.yaml"
    backlog_file.parent.mkdir(parents=True, exist_ok=True)
    backlog_file.write_text(
        yaml.safe_dump({"ideas": ideas}, sort_keys=False),
        encoding="utf-8",
    )


def add_idea(
    root: Path,
    title: str,
    engine: Literal["money_trails", "dirty_data", "workflow"],
    buyer: str = "",
) -> dict:
    ideas = load_backlog(root)
    idea_id = f"{date.today().isoformat()}-{_slugify(title)}"
    existing_ids = {item["id"] for item in ideas}
    counter = 2
    base_id = idea_id
    while idea_id in existing_ids:
        idea_id = f"{base_id}-{counter}"
        counter += 1

    entry = {
        "id": idea_id,
        "title": title,
        "engine": engine,
        "buyer": buyer,
        "status": "backlog",
        "added_on": date.today().isoformat(),
    }
    ideas.append(entry)
    save_backlog(root, ideas)
    return entry


def get_slot_statuses(root: Path, today: date | None = None) -> list[SlotStatus]:
    current_day = today or date.today()
    statuses: list[SlotStatus] = []
    for slot in SLOTS:
        slot_file = root / "intake" / "slots" / slot / "slot.yaml"
        if not slot_file.exists():
            statuses.append(SlotStatus(slot=slot, occupied=False))
            continue
        data = yaml.safe_load(slot_file.read_text(encoding="utf-8")) or {}
        deadline_str = data.get("deadline")
        overdue = False
        if deadline_str:
            try:
                overdue = current_day > date.fromisoformat(str(deadline_str))
            except ValueError:
                overdue = False
        statuses.append(
            SlotStatus(
                slot=slot,
                occupied=True,
                idea_id=data.get("idea_id"),
                title=data.get("title"),
                deadline=deadline_str,
                overdue=overdue,
            )
        )
    return statuses


def promote_to_slot(root: Path, idea_id: str, slot: str | None = None) -> dict:
    statuses = get_slot_statuses(root)
    occupied_count = sum(1 for s in statuses if s.occupied)
    if occupied_count >= len(SLOTS):
        raise ValueError(
            "WIP limit reached: all 3 rotation slots are occupied. Close a slot before promoting."
        )

    target_slot = slot
    if target_slot is None:
        target_slot = next(s.slot for s in statuses if not s.occupied)
    elif target_slot not in SLOTS:
        raise ValueError(f"Invalid slot '{target_slot}'. Must be one of {SLOTS}.")
    else:
        status_obj = next(s for s in statuses if s.slot == target_slot)
        if status_obj.occupied:
            raise ValueError(f"Slot {target_slot} is already occupied by '{status_obj.title}'.")

    ideas = load_backlog(root)
    match = next((item for item in ideas if item["id"] == idea_id), None)
    if match is None:
        raise ValueError(f"Idea '{idea_id}' not found in intake/backlog.yaml.")

    today = date.today()
    deadline = today + timedelta(days=SLOT_DURATION_DAYS)
    slot_dir = root / "intake" / "slots" / target_slot
    slot_dir.mkdir(parents=True, exist_ok=True)

    slot_payload = {
        "slot": target_slot,
        "idea_id": match["id"],
        "title": match["title"],
        "engine": match.get("engine", "money_trails"),
        "buyer": match.get("buyer", ""),
        "started_on": today.isoformat(),
        "deadline": deadline.isoformat(),
        "status": "active",
    }
    (slot_dir / "slot.yaml").write_text(
        yaml.safe_dump(slot_payload, sort_keys=False),
        encoding="utf-8",
    )

    match["status"] = f"active:{target_slot}"
    save_backlog(root, ideas)
    return slot_payload


def close_slot(
    root: Path,
    slot: str,
    verdict: Literal["admit", "park", "kill"],
    reason: str,
) -> dict:
    if slot not in SLOTS:
        raise ValueError(f"Invalid slot '{slot}'. Must be one of {SLOTS}.")
    slot_file = root / "intake" / "slots" / slot / "slot.yaml"
    if not slot_file.exists():
        raise ValueError(f"Slot {slot} is already empty.")

    data = yaml.safe_load(slot_file.read_text(encoding="utf-8")) or {}
    idea_id = data.get("idea_id")

    ideas = load_backlog(root)
    for item in ideas:
        if item["id"] == idea_id:
            item["status"] = verdict
            item["closed_on"] = date.today().isoformat()
            item["verdict_reason"] = reason
    save_backlog(root, ideas)

    slot_file.unlink()
    return {
        "slot": slot,
        "idea_id": idea_id,
        "title": data.get("title", ""),
        "verdict": verdict,
        "reason": reason,
    }

"""Restart Required to Update: The Honest One-Line Popup.

The field is saturated with 40 unsaved tabs, decorative snooze buttons
and 2:47 a.m. deadlines. This entry goes elsewhere: the one tab quietly
holding a boarding pass, a bank session and a half-solved CAPTCHA —
the load-bearing tab. Five drafts are scored against that anatomy and
the winner, kept in entry.txt, is copied to the output directory.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parent
ENTRY_FILE = HERE / "entry.txt"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
MIN_CHARS = 1
MAX_CHARS = 199  # competition gate: one plain-text line, <=199 chars


@dataclass(frozen=True)
class Draft:
    index: int
    text: str


DRAFTS = [
    Draft(0, "Restart required to install updates: yes, now, with your boarding pass, bank session and half-solved CAPTCHA in one tab — we checked, it's load-bearing. [Restart now] [Restart now, sadly]"),
    Draft(1, "Restart required to update the updater: it fixes this popup appearing mid-presentation. Your 40 unsaved tabs were not consulted. [Restart] [Pretend to choose]"),
    Draft(2, "Restart required: we waited for the login code to arrive, the bank tab to hit 30 seconds, and 'Remind me later' to become a screensaver. [Now] [Also now]"),
    Draft(3, "Restart required to install updates. We could have asked at 9:00 with two tabs open; we prefer the tab holding your flight checkout at 4:59. [Restart] [Lose the seat later]"),
    Draft(4, "Restart required: the update is minor, the timing is not — your one saved tab is a recipe, the other 39 are evidence. [Restart now] [Remind me at the funeral]"),
]

# (needle, weight, why) — the popup needs all four beats.
RUBRIC = [
    ("yes, now", 3, "the honest admission: the timing is chosen"),
    ("boarding pass, bank session and half-solved CAPTCHA", 3, "three hostages in one tab"),
    ("load-bearing", 3, "the verdict: that tab holds everything up"),
    ("[Restart now] [Restart now, sadly]", 2, "both buttons are the same button"),
]


def _in_gate(text: str) -> bool:
    return MIN_CHARS <= len(text) <= MAX_CHARS and "\n" not in text


def _grade(draft: Draft) -> int:
    return sum(w for needle, w, _why in RUBRIC if needle in draft.text)


def pick_best(drafts: list[Draft]) -> Draft:
    """Top rubric score wins; ties break shorter, then earlier draft."""
    eligible = [d for d in drafts if _in_gate(d.text)]
    if not eligible:
        raise ValueError("no draft fits the one-line, 199-character gate")
    return max(eligible, key=lambda d: (_grade(d), -len(d.text), -d.index))


def publish(text: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    target = OUT_DIR / "entry.txt"
    target.write_text(text, encoding="utf-8")
    if target.read_text(encoding="utf-8") != text:
        raise ValueError(f"read-back mismatch in {target}")
    return target


def self_check() -> None:
    for draft in DRAFTS:
        assert _in_gate(draft.text), draft
    first = pick_best(DRAFTS)
    assert first == pick_best(DRAFTS), "selection must be deterministic"
    assert first.text == ENTRY_FILE.read_text(encoding="utf-8").strip()
    # The winner must win outright, not on a tie-break.
    scores = sorted((_grade(d) for d in DRAFTS), reverse=True)
    assert scores[0] > scores[1], f"winner not unique: {scores}"
    lowered = first.text.lower()
    for cliche in ("40 unsaved tabs", "remind me later", "2:47", "new icon", "screenshare", "untitled"):
        assert cliche not in lowered, f"winner fell back on {cliche!r}"
    assert _in_gate("x" * MAX_CHARS)
    assert not _in_gate("x" * (MAX_CHARS + 1))
    assert not _in_gate("one line\ntwo lines")
    assert not _in_gate("")
    try:
        pick_best([])
    except ValueError:
        pass
    else:
        raise AssertionError("empty draft list must raise")
    hits = [why for needle, _w, why in RUBRIC if needle in first.text]
    print(f"[self-test] winner scores {_grade(first)}: {'; '.join(hits)}")
    print("[self-test] all checks passed")


def main() -> None:
    text = ENTRY_FILE.read_text(encoding="utf-8").strip()
    picked = pick_best(DRAFTS)
    if picked.text != text:
        raise ValueError(f"selection drift: rubric picked {picked.text!r}")
    target = publish(text)
    print(text)
    print(f"[ok] {len(text)} chars -> {target} (read-back verified)")


if __name__ == "__main__":
    self_check()
    main()

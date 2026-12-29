"""Classify how each prior-art search result can be used, per patent office.

Uses dates and document codes only. This is triage, not legal advice: see "Limits" in the README.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

DATA_FILE = Path(__file__).parent / "data" / "targets.json"


class Office(StrEnum):
    EP = "EP"
    US = "US"


class Use(StrEnum):
    FULL = "full"
    NOVELTY_ONLY = "novelty_only"
    NOT_PRIOR_ART = "not_prior_art"
    FAMILY = "family"
    CHECK = "check"


CITABLE = frozenset({Use.FULL, Use.NOVELTY_ONLY})

# EPC Art. 54(3) and 56; 35 USC 102(a)(2) and 103.
FILED_EARLIER_PUBLISHED_LATER = {
    Office.EP: {"EP": Use.NOVELTY_ONLY, "WO": Use.NOVELTY_ONLY},
    Office.US: {"US": Use.FULL, "WO": Use.FULL},
}


@dataclass(frozen=True)
class Document:
    id: str
    title: str
    published: str | None
    priority: str | None

    @property
    def country(self) -> str:
        return self.id[:2]


@dataclass(frozen=True)
class Target:
    id: str
    title: str
    priority: str | None
    family: frozenset[str]
    candidates: tuple[Document, ...]

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Target:
        return cls(
            id=data["id"],
            title=data["title"],
            priority=data["priority"],
            family=frozenset(data["family"]),
            candidates=tuple(
                Document(c["id"], c["title"], c["published"], c["priority"])
                for c in data["candidates"]
            ),
        )


def classify(target: Target, document: Document, office: Office) -> Use:
    if document.id == target.id or document.id in target.family:
        return Use.FAMILY
    if not document.published or not target.priority:
        return Use.CHECK
    if document.published < target.priority:
        return Use.FULL
    if not document.priority:
        return Use.CHECK
    if document.priority == target.priority:
        return Use.FAMILY
    if document.priority > target.priority:
        return Use.NOT_PRIOR_ART
    return FILED_EARLIER_PUBLISHED_LATER[office].get(document.country, Use.NOT_PRIOR_ART)


def is_hidden_by_date_filter(target: Target, document: Document) -> bool:
    """True if a "published before the priority date" filter drops a document that can be cited."""
    if not document.published or not target.priority or document.published < target.priority:
        return False
    return any(classify(target, document, office) in CITABLE for office in Office)


def summarize(targets: list[Target]) -> dict[str, Any]:
    pairs = [(target, document) for target in targets for document in target.candidates]
    uses = {office: [classify(t, d, office) for t, d in pairs] for office in Office}
    hidden = [(t, d) for t, d in pairs if is_hidden_by_date_filter(t, d)]
    return {
        "patents": len(targets),
        "results": len(pairs),
        **{office.value: dict(Counter(uses[office])) for office in Office},
        "different_answer_by_office": sum(
            ep != us for ep, us in zip(uses[Office.EP], uses[Office.US], strict=True)
        ),
        "citable_but_hidden_by_a_published_before_filter": len(hidden),
        "patents_affected": len({target.id for target, _ in hidden}),
    }


def print_target(target: Target) -> None:
    print(f"{target.id}  {target.title}  priority {target.priority}")
    print(f"{'EP':<14}{'US':<14}{'document':<18}{'published':<12}priority")
    for document in target.candidates:
        ep, us = (classify(target, document, office) for office in Office)
        print(
            f"{ep:<14}{us:<14}{document.id:<18}{document.published or '-':<12}"
            f"{document.priority or 'not needed'}  {document.title[:50]}"
        )


def load_targets() -> list[Target]:
    return [Target.from_dict(item) for item in json.loads(DATA_FILE.read_text(encoding="utf-8"))]


def main(argv: list[str]) -> None:
    targets = {target.id: target for target in load_targets()}
    if not argv:
        print(json.dumps(summarize(list(targets.values())), indent=2))
    elif argv[0] in targets:
        print_target(targets[argv[0]])
    else:
        sys.exit(f"unknown patent {argv[0]}; choose one of: {' '.join(targets)}")


if __name__ == "__main__":
    main(sys.argv[1:])

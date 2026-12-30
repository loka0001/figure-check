"""Read figures in English and Arabic text, and look each one up in the sources."""
from __future__ import annotations

import re
from dataclasses import dataclass
from itertools import permutations

_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬٪", "0123456789.,%")
_SCALE = {"thousand": 1e3, "k": 1e3, "ألف": 1e3, "آلاف": 1e3, "الف": 1e3, "million": 1e6, "m": 1e6, "mn": 1e6, "مليون": 1e6, "ملايين": 1e6,
          "billion": 1e9, "bn": 1e9, "b": 1e9, "مليار": 1e9, "مليارات": 1e9, "trillion": 1e12, "tn": 1e12, "تريليون": 1e12}
_PERCENT = {"%", "percent", "per cent", "في المئة", "في المائة", "بالمئة", "بالمائة"}
_words = sorted([*_SCALE, *_PERCENT], key=len, reverse=True)
# An Arabic letter may touch the number, as in و٢١٪ ("and 21%"). A Latin one means a code, such as A4.
_FIGURE = re.compile(r"(?<![A-Za-z0-9_.,/-])(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?:\s?(" + "|".join(map(re.escape, _words)) + r")(?!\w))?(?![\w/]|[.,]\d)", re.IGNORECASE)


@dataclass(frozen=True)
class Figure:
    text: str
    value: float
    percent: bool
    sentence: str
    decimals: int  # how precisely it was written, in its own scale
    scale: float


@dataclass(frozen=True)
class Finding:
    figure: Figure
    status: str  # found | calculated | not found
    sources: tuple[str, ...] = ()
    how: str = ""


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?؟])\s+|\n+", text) if s.strip()]


def figures(text: str, *, years: bool = False) -> list[Figure]:
    """Figures in order. Plain years such as 2026 are left out, because they're rarely a claim."""
    found = []
    for sentence in _sentences(text):
        for match in _FIGURE.finditer(sentence.translate(_DIGITS)):
            number, unit = match.group(1).replace(",", ""), (match.group(2) or "").lower()
            percent, scale = unit in _PERCENT, _SCALE.get(unit, 1.0)
            if not years and not unit and "," not in match.group(1) and re.fullmatch(r"(19|20)\d\d", number):
                continue
            decimals = len(number.partition(".")[2])
            found.append(Figure(sentence[match.start():match.end()], round(float(number) * scale, 6), percent, sentence, decimals, scale))
    return found


def _matches(claim: Figure, value: float) -> bool:
    """Equal once the source is rounded as the report wrote it, so 3.6 million matches 3,598,000."""
    return round(value / claim.scale, claim.decimals) == round(claim.value / claim.scale, claim.decimals)


def check(report: str, sources: dict[str, str]) -> list[Finding]:
    """One finding for each figure in the report.

    found:      a source has the figure, or a more exact version of it.
    calculated: two figures in one source give it, as a change, share, sum or difference. Someone should confirm it.
    not found:  no source supports it.
    """
    known = {name: figures(text, years=True) for name, text in sources.items()}
    findings = []
    for claim in figures(report):
        names = tuple(n for n, items in known.items() if any(i.percent == claim.percent and _matches(claim, i.value) for i in items))
        if names:
            findings.append(Finding(claim, "found", names))
            continue
        how, where = "", ""
        for name, items in known.items():
            plain = [i for i in items if not i.percent and not (i.scale == 1 and 1900 <= i.value < 2100)]
            for a, b in permutations(plain, 2):
                options = ([(abs(b.value - a.value) / a.value * 100, f"change from {a.text} to {b.text}"), (a.value / b.value * 100, f"{a.text} as a share of {b.text}")]
                           if claim.percent and a.value and b.value else
                           [] if claim.percent else [(a.value + b.value, f"{a.text} plus {b.text}"), (a.value - b.value, f"{a.text} minus {b.text}")])
                for value, text in options:
                    if value > 0 and _matches(claim, value):
                        how, where = text, name
                        break
                if how:
                    break
            if how:
                break
        findings.append(Finding(claim, "calculated", (where,), how) if how else Finding(claim, "not found"))
    return findings

"""Version B: the same report, organised so that it is easy to change.

Run:  python grades_clean.py            (reads scores.csv next to this file)
"""
import csv
from collections import Counter
from pathlib import Path
from statistics import mean

WEIGHTS = {"homework": 0.3, "midterm": 0.3, "final": 0.4}
CUTOFFS = [(80, "A"), (70, "B"), (60, "C"), (50, "D"), (0, "F")]


def read_scores(path: str | Path) -> dict[str, float]:
    """Return {student name: weighted total} read from a CSV file with a header row."""
    with open(path, newline="") as f:
        return {row["name"]: weighted_total(row) for row in csv.DictReader(f)}


def weighted_total(row: dict[str, str]) -> float:
    """Combine the component scores of one CSV row using WEIGHTS."""
    return sum(float(row[part]) * w for part, w in WEIGHTS.items())


def to_grade(score: float) -> str:
    """Map a total score (0-100) to a letter grade using CUTOFFS."""
    for cutoff, grade in CUTOFFS:
        if score >= cutoff:
            return grade
    raise ValueError(f"score must be at least 0, got {score}")


def report(totals: dict[str, float]) -> None:
    """Print one line per student, then the class average and the grade counts."""
    for name, score in totals.items():
        print(f"{name:<6} {score:5.1f}  {to_grade(score)}")
    counts = Counter(to_grade(s) for s in totals.values())
    print(f"average {mean(totals.values()):.1f}", dict(sorted(counts.items())))


if __name__ == "__main__":
    report(read_scores(Path(__file__).with_name("scores.csv")))

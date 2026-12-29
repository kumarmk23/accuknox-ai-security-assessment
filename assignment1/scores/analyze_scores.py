"""Fetch student scores via HTTP, calculate mean and save a bar chart."""
import argparse
import math
import statistics
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from assignment1.http_json import get_json


def parse_scores(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("students"), list):
        raise ValueError("Expected a students array")
    pairs = []
    ids = set()
    for student in payload["students"]:
        if not isinstance(student, dict):
            raise ValueError("Invalid student record")
        label, score = student.get("student_id"), student.get("score")
        if not isinstance(label, str) or not label.strip() or label.strip() in ids:
            raise ValueError("Student IDs must be nonempty and unique")
        if type(score) not in (int, float) or not math.isfinite(score) or not 0 <= score <= 100:
            raise ValueError(f"Invalid score for {label}; expected 0–100")
        ids.add(label.strip())
        pairs.append((label.strip(), score))
    if not pairs:
        raise ValueError("No scores available")
    return pairs


def analyze(url, chart):
    pairs = parse_scores(get_json(url))
    labels, scores = zip(*pairs)
    average = statistics.mean(scores)
    chart = Path(chart)
    chart.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    bars = ax.bar(labels, scores, color="#27758a", width=0.6)
    ax.bar_label(bars, fmt="%g", padding=-15, color="white", fontweight="bold")
    ax.axhline(average, color="#bf572a", linestyle="--", label=f"Mean: {average:.2f}")
    ax.set(title="Synthetic student test scores", xlabel="Student ID", ylabel="Score (out of 100)", ylim=(0, 110))
    ax.set_yticks(range(0, 101, 20))
    ax.legend(loc="upper right", frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(chart, dpi=150)
    plt.close(fig)
    print(f"Students: {len(scores)}; average: {average:.2f}/100")
    print(f"Chart: {chart}")
    return average


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000/api/scores")
    parser.add_argument("--chart", type=Path, default=Path("output/scores.png"))
    args = parser.parse_args()
    try:
        analyze(args.url, args.chart)
    except (ValueError, OSError) as exc:
        print(f"Scores error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

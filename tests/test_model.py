import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from models.vulnerability_model import assess, load_rows, priority_level, vulnerability_score


def test_scores_in_range():
    for row in load_rows():
        score, drivers = vulnerability_score(row)
        assert 0 <= score <= 1
        assert len(drivers) == 3


def test_ranking_sorted():
    results = assess(load_rows())
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)


def test_priority_levels():
    assert priority_level(0.65) == "Critical"
    assert priority_level(0.30) == "Monitor"


if __name__ == "__main__":
    test_scores_in_range(); test_ranking_sorted(); test_priority_levels()
    print("All tests passed")

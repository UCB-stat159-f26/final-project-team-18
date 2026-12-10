"""Tests for src/timeutils.py. Run from the repo root with:  python -m pytest tests/"""

import matplotlib

matplotlib.use("Agg")  # draw plots without opening a window

import pandas as pd
import pytest

from src.timeutils import add_time_features, count_by_time, load_dataset, plot_time_heatmap


@pytest.fixture
def sample_df():
    """Three rows: Monday 08:00, Saturday 23:00, and one bad timestamp."""
    return pd.DataFrame(
        {
            "when": ["2024-01-01 08:15:00", "2024-03-16 23:59:00", "not a date"],
            "type": ["A", "B", "A"],
        }
    )


# ---- load_dataset ----

def test_load_dataset_cleans_column_names(tmp_path):
    pd.DataFrame({"Call Type": [1], "Date/Time ": [2]}).to_csv(tmp_path / "x.csv", index=False)
    df = load_dataset("x", data_dir=str(tmp_path))
    assert list(df.columns) == ["call_type", "date_time"]


def test_load_dataset_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_dataset("does_not_exist", data_dir=str(tmp_path))


# ---- add_time_features ----

def test_add_time_features_values(sample_df):
    out = add_time_features(sample_df, "when")
    assert len(out) == 2  # bad timestamp dropped
    assert list(out["hour"]) == [8, 23]
    assert list(out["weekday"]) == [0, 5]  # Monday, Saturday
    assert list(out["month"]) == [1, 3]
    assert list(out["weekend"]) == [False, True]
    assert list(out["weekday_name"]) == ["Monday", "Saturday"]


def test_add_time_features_does_not_modify_input(sample_df):
    add_time_features(sample_df, "when")
    assert "hour" not in sample_df.columns


def test_add_time_features_bad_column(sample_df):
    with pytest.raises(KeyError):
        add_time_features(sample_df, "nope")


# ---- count_by_time ----

def test_count_by_time_includes_zeros(sample_df):
    counts = count_by_time(add_time_features(sample_df, "when"), "hour")
    assert len(counts) == 24
    assert counts[8] == 1 and counts[23] == 1 and counts[0] == 0


def test_count_by_time_normalize_sums_to_one(sample_df):
    shares = count_by_time(add_time_features(sample_df, "when"), "weekday", normalize=True)
    assert len(shares) == 7
    assert shares.sum() == pytest.approx(1.0)


def test_count_by_time_bad_unit(sample_df):
    with pytest.raises(ValueError):
        count_by_time(add_time_features(sample_df, "when"), "minute")


# ---- plot_time_heatmap ----

def test_plot_time_heatmap_saves_file(sample_df, tmp_path):
    path = tmp_path / "figs" / "heat.png"
    fig, ax = plot_time_heatmap(add_time_features(sample_df, "when"), title="t", save_path=str(path))
    assert path.exists()
    assert ax.get_title() == "t"

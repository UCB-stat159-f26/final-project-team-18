"""Shared helper functions for the STAT 159 Project 3 time-of-activity analysis.

Every analysis notebook imports from here so that all datasets get the same
time features, the same counting logic, and the same plot style.

Usage from a notebook in the repo root:

    from src.timeutils import load_dataset, add_time_features, count_by_time, plot_time_heatmap
"""

import os
import re

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

# Full ranges for each time unit, so counts include zeros for empty slots.
UNIT_RANGES = {
    "hour": list(range(24)),
    "weekday": list(range(7)),  # 0 = Monday ... 6 = Sunday
    "month": list(range(1, 13)),
}

WEEKDAY_LABELS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _clean_column_name(name):
    """Lowercase a column name and replace spaces/punctuation with underscores."""
    name = str(name).strip().lower()
    name = re.sub(r"[^0-9a-z]+", "_", name)
    return name.strip("_")


def load_dataset(name, data_dir="data/raw"):
    """Read a raw BPD CSV and standardize its column names.

    Parameters
    ----------
    name : str
        File name without the ``.csv`` extension, e.g. ``"stops"`` reads
        ``data/raw/stops.csv``.
    data_dir : str, optional
        Folder containing the raw CSV files. Default is ``"data/raw"``.

    Returns
    -------
    pandas.DataFrame
        The dataset with column names lowercased and with spaces and
        punctuation replaced by underscores (``"Call Type"`` -> ``"call_type"``).

    Raises
    ------
    FileNotFoundError
        If ``data_dir/name.csv`` does not exist.
    """
    path = os.path.join(data_dir, f"{name}.csv")
    if not os.path.exists(path):
        raise FileNotFoundError(f"No file found at {path}")
    df = pd.read_csv(path, low_memory=False)
    df.columns = [_clean_column_name(c) for c in df.columns]
    return df


def add_time_features(df, timestamp_col):
    """Add hour, weekday, month, and weekend columns from a timestamp column.

    Parameters
    ----------
    df : pandas.DataFrame
        Input data. It is not modified; a copy is returned.
    timestamp_col : str
        Name of the column holding date-times (strings or datetimes).
        Values that cannot be parsed become missing (NaT) and are dropped.

    Returns
    -------
    pandas.DataFrame
        Copy of ``df`` with rows that had unparseable timestamps removed, and
        these new columns:

        - ``timestamp`` (datetime64): the parsed timestamp
        - ``hour`` (int): 0-23
        - ``weekday`` (int): 0 = Monday ... 6 = Sunday
        - ``weekday_name`` (str): "Monday" ... "Sunday"
        - ``month`` (int): 1-12
        - ``weekend`` (bool): True on Saturday and Sunday

    Raises
    ------
    KeyError
        If ``timestamp_col`` is not a column of ``df``.
    """
    if timestamp_col not in df.columns:
        raise KeyError(f"Column '{timestamp_col}' not found in DataFrame")
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out[timestamp_col], errors="coerce")
    out = out.dropna(subset=["timestamp"]).copy()
    out["hour"] = out["timestamp"].dt.hour.astype(int)
    out["weekday"] = out["timestamp"].dt.day_of_week.astype(int)
    out["weekday_name"] = out["timestamp"].dt.day_name()
    out["month"] = out["timestamp"].dt.month.astype(int)
    out["weekend"] = out["weekday"] >= 5
    return out


def count_by_time(df, unit, normalize=False):
    """Count rows per hour, weekday, or month.

    Parameters
    ----------
    df : pandas.DataFrame
        Data that already has time features (see ``add_time_features``).
    unit : str
        One of ``"hour"``, ``"weekday"``, or ``"month"``.
    normalize : bool, optional
        If True, return shares that sum to 1 instead of raw counts, so that
        datasets of different sizes can be compared. Default False.

    Returns
    -------
    pandas.Series
        Indexed by every value of ``unit`` (0-23, 0-6, or 1-12), including
        slots with zero rows. Named ``"count"`` or ``"share"``.

    Raises
    ------
    ValueError
        If ``unit`` is not one of the allowed values.
    """
    if unit not in UNIT_RANGES:
        raise ValueError(f"unit must be one of {list(UNIT_RANGES)}, got '{unit}'")
    counts = df[unit].value_counts().reindex(UNIT_RANGES[unit], fill_value=0)
    counts.index.name = unit
    if normalize:
        total = counts.sum()
        counts = counts / total if total > 0 else counts.astype(float)
        counts.name = "share"
    else:
        counts.name = "count"
    return counts


def plot_time_heatmap(df, title="", save_path=None, cmap="viridis"):
    """Plot an hour-by-weekday heatmap of row counts.

    Parameters
    ----------
    df : pandas.DataFrame
        Data that already has ``hour`` and ``weekday`` columns.
    title : str, optional
        Plot title.
    save_path : str or None, optional
        If given (e.g. ``"figures/stops_heatmap.png"``), the figure is saved
        there and any missing folders are created.
    cmap : str, optional
        Matplotlib colormap name. Keep the default so every dataset matches.

    Returns
    -------
    tuple of (matplotlib.figure.Figure, matplotlib.axes.Axes)
        The figure and axes, so the caller can adjust them further.
    """
    table = (
        pd.crosstab(df["weekday"], df["hour"])
        .reindex(index=UNIT_RANGES["weekday"], columns=UNIT_RANGES["hour"], fill_value=0)
    )
    fig, ax = plt.subplots(figsize=(12, 4))
    im = ax.imshow(table.values, aspect="auto", cmap=cmap)
    ax.set_xticks(np.arange(24))
    ax.set_xticklabels(UNIT_RANGES["hour"])
    ax.set_yticks(np.arange(7))
    ax.set_yticklabels(WEEKDAY_LABELS)
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Day of week")
    ax.set_title(title)
    fig.colorbar(im, ax=ax, label="Count")
    fig.tight_layout()
    if save_path is not None:
        folder = os.path.dirname(save_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        fig.savefig(save_path, dpi=150)
    return fig, ax

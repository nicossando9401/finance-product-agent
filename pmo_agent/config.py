"""Paths, settings and fiscal calendar helpers."""
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUTPUT = ROOT / "output"


@lru_cache
def settings():
    return yaml.safe_load((ROOT / "config.yaml").read_text())


@lru_cache
def objectives():
    return yaml.safe_load((DATA / "strategy.yaml").read_text())["objectives"]


def as_of():
    d = settings()["planning_as_of"]
    return d if isinstance(d, date) else date.fromisoformat(str(d))


def _month_start(idx):
    return date(idx // 12, idx % 12 + 1, 1)


def fiscal_quarter(d):
    """Return (fiscal_year, quarter, start, end) for a date. A fiscal year is named by the year it ends in."""
    sm = settings()["fiscal_year_start_month"]
    offset = (d.month - sm) % 12
    q = offset // 3 + 1
    fy = d.year + 1 if (d.month >= sm and sm != 1) else d.year
    start_idx = d.year * 12 + d.month - 1 - offset % 3
    return fy, q, _month_start(start_idx), _month_start(start_idx + 3) - timedelta(days=1)


def upcoming_quarters(n=None):
    """The next n fiscal quarters after the planning date, as dicts with label/start/end."""
    n = n or settings()["quarters_to_plan"]
    out, d = [], fiscal_quarter(as_of())[3] + timedelta(days=1)
    for _ in range(n):
        fy, q, start, end = fiscal_quarter(d)
        out.append({"label": f"FY{fy % 100} Q{q}", "start": start, "end": end})
        d = end + timedelta(days=1)
    return out
